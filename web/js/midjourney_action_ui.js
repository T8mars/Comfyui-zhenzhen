import { app } from "../../../scripts/app.js";
import { setZhenzhenInputVisible, setZhenzhenWidgetVisible } from "./dynamic_widget_ui.js";

const NODE_NAME = "Comfly_midjourney_lowprice";
const ALWAYS_VISIBLE = new Set(["operation", "skip_error"]);
const IMAGE_FIELDS = [
    "image1", "image_url1",
    "image2", "image_url2",
    "image3", "image_url3",
    "image4", "image_url4",
];
const STRUCTURED_FIELDS = [
    "quality", "style", "version", "seed", "negative_prompt",
    "stylize", "chaos", "weird", "tile", "niji", "iw", "cw", "sw",
    "cref", "sref", "dref", "dw", "repeat", "raw", "draft", "hd",
    "stop", "extra",
];

function originalNodeName(name) {
    const prefix = "ComflyConcurrent_";
    const suffix = "_Submit";
    if (name.startsWith(prefix) && name.endsWith(suffix)) {
        return name.slice(prefix.length, -suffix.length);
    }
    return name;
}

const ACTION_FIELDS = {
    "midjourney-imagine": [
        "prompt", "speed", "size", ...STRUCTURED_FIELDS, ...IMAGE_FIELDS,
        "metadata_json",
    ],
    "midjourney-blend": [
        "speed", "size", "dimensions", ...IMAGE_FIELDS, "metadata_json",
    ],
    "midjourney-describe": [
        "speed", "image1", "image_url1", "metadata_json",
    ],
    "midjourney-edits": [
        "prompt", "speed", "size", ...STRUCTURED_FIELDS, ...IMAGE_FIELDS,
        "metadata_json",
    ],
    "midjourney-upscale": [
        "task_id", "index", "custom_id", "speed", "metadata_json",
    ],
    "midjourney-variation": [
        "task_id", "index", "custom_id", "speed", "metadata_json",
    ],
    "midjourney-high-variation": [
        "task_id", "index", "custom_id", "speed", "metadata_json",
    ],
    "midjourney-low-variation": [
        "task_id", "index", "custom_id", "speed", "metadata_json",
    ],
    "midjourney-reroll": [
        "task_id", "custom_id", "speed", "metadata_json",
    ],
    "midjourney-zoom": [
        "task_id", "index", "custom_id", "zoom_ratio", "speed",
        "metadata_json",
    ],
    "midjourney-pan": [
        "task_id", "index", "custom_id", "direction", "speed",
        "metadata_json",
    ],
    "midjourney-inpaint": [
        "task_id", "index", "custom_id", "speed", "metadata_json",
    ],
    "midjourney-modal": [
        "task_id", "prompt", "speed", "modal_mode", "mask", "mask_url",
        "metadata_json",
    ],
    "midjourney-video": [
        "prompt", "image1", "image_url1", "task_id", "index",
        "video_type", "animate_mode", "motion", "batch_size",
        "end_image", "end_url",
    ],
    "midjourney-remix-strong": [
        "task_id", "index", "prompt", "speed",
    ],
    "midjourney-remix-subtle": [
        "task_id", "index", "prompt", "speed",
    ],
};

const MANAGED_FIELDS = new Set(
    Object.values(ACTION_FIELDS).flat().concat([...ALWAYS_VISIBLE], "thinking", "personalize"),
);

function withLegacySeedControl(node, data) {
    const values = data?.widgets_values;
    const seedIndex = node.widgets?.findIndex((widget) => widget.name === "seed") ?? -1;
    // The bundled older examples saved 46 values without the implicit seed
    // control. Confirm the old niji/iw types before inserting the missing slot.
    if (values?.length !== 46 || seedIndex !== 8 ||
        node.widgets[seedIndex + 1]?.name !== "control_after_generate" ||
        typeof values[14] !== "boolean" || typeof values[15] !== "number") {
        return data;
    }
    return {
        ...data,
        widgets_values: [...values.slice(0, seedIndex + 1), "fixed", ...values.slice(seedIndex + 1)],
    };
}

function setWidgetVisible(widget, visible) {
    if (!widget || !MANAGED_FIELDS.has(widget.name)) {
        return;
    }
    setZhenzhenWidgetVisible(widget, visible);
}

function activeFields(node) {
    const operationWidget = node.widgets?.find(
        (widget) => widget.name === "operation",
    );
    const operation = String(
        operationWidget?.value ?? "midjourney-imagine",
    );
    const fields = new Set(ACTION_FIELDS[operation] ?? []);
    if (operation === "midjourney-imagine") {
        const value = (name) => node.widgets?.find(w => w.name === name)?.value;
        const flags = [value("prompt"), value("extra")].join(" ");
        const v9 = value("version") === "9" || /(?:^|\s)--(?:version|v)(?:\s+|=)9(?=\s|$)/i.test(flags);
        fields.add("personalize");
        if (v9) {
            fields.add("thinking");
            // Keep conflicting legacy values visible so the user can clear them.
            for (const [key, inactive] of Object.entries({
                niji: false, draft: false, quality: "unset", cref: "", dref: "", cw: -1, dw: -1, stop: 0,
            })) {
                if (value(key) === inactive && !node.inputs?.some(p => p.name === key && p.link != null)) {
                    fields.delete(key);
                }
            }
        }
    }
    for (const name of ALWAYS_VISIBLE) {
        fields.add(name);
    }
    if (operation === "midjourney-modal") {
        const modeWidget = node.widgets?.find(
            (widget) => widget.name === "modal_mode",
        );
        if (String(modeWidget?.value ?? "region") === "outpaint") {
            fields.delete("mask");
            fields.delete("mask_url");
        }
    }
    return fields;
}

function refreshNode(node) {
    const fields = activeFields(node);
    for (const widget of node.widgets ?? []) {
        setWidgetVisible(widget, fields.has(widget.name));
    }
    for (const input of node.inputs ?? []) {
        if (!MANAGED_FIELDS.has(input.name)) {
            continue;
        }
        setZhenzhenInputVisible(node, input, fields.has(input.name));
    }
    requestAnimationFrame(() => {
        const computed = node.computeSize?.();
        if (computed) {
            node.setSize?.([
                Math.max(node.size?.[0] ?? 340, computed[0], 340),
                Math.max(computed[1], 120),
            ]);
        }
        node.setDirtyCanvas?.(true, true);
    });
}

function wrapRefreshWidget(node, name) {
    const widget = node.widgets?.find((candidate) => candidate.name === name);
    if (!widget || widget.zhenzhenMidjourneyCallback) {
        return;
    }
    const originalCallback = widget.callback;
    widget.callback = (...args) => {
        const result = originalCallback?.apply(widget, args);
        refreshNode(node);
        return result;
    };
    widget.zhenzhenMidjourneyCallback = true;
}

app.registerExtension({
    name: "ComfyuiZhenzhen.MidjourneyActionUI",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (originalNodeName(nodeData.name) !== NODE_NAME) {
            return;
        }
        const originalConfigure = nodeType.prototype.configure;
        nodeType.prototype.configure = function (data, ...args) {
            return originalConfigure.call(this, withLegacySeedControl(this, data), ...args);
        };
        const originalOnNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            const result = originalOnNodeCreated?.apply(this, arguments);
            wrapRefreshWidget(this, "operation");
            for (const name of ["modal_mode", "version", "prompt", "extra"]) {
                wrapRefreshWidget(this, name);
            }
            refreshNode(this);
            return result;
        };

        const originalOnConfigure = nodeType.prototype.onConfigure;
        nodeType.prototype.onConfigure = function () {
            const result = originalOnConfigure?.apply(this, arguments);
            refreshNode(this);
            return result;
        };

        const originalOnConnectionsChange =
            nodeType.prototype.onConnectionsChange;
        nodeType.prototype.onConnectionsChange = function () {
            const result = originalOnConnectionsChange?.apply(this, arguments);
            refreshNode(this);
            return result;
        };
    },
});
