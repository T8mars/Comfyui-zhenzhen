import { app } from "../../../scripts/app.js";
import { resizeZhenzhenNode, setZhenzhenInputVisible, setZhenzhenWidgetVisible } from "./dynamic_widget_ui.js";

const kindOf = (name) => {
    const key = String(name ?? "").replace(/^ComflyConcurrent_(.*)_Submit$/, "$1");
    if (key === "T8Zhenzhen_Qwen_Image_35_LowPrice") return "qwen35";
    if (key === "T8Zhenzhen_Smart_Erase_LowPrice") return "smart-erase";
    if (key === "T8Zhenzhen_Seedance_26_Discount_T2V_I2V_LowPrice") return "discount26";
    if (key === "T8Zhenzhen_H3_Tudou_Drama_LowPrice") return "h3";
    if (key === "T8Zhenzhen_SubQ_Snap_13_LowPrice") return "subq";
    if (key === "T8Zhenzhen_Inworld_TTS2_LowPrice") return "inworld";
    if (key === "T8Zhenzhen_Seedance_26_Discount_LowPrice") return "seedance26-discount";
    if (key === "T8Zhenzhen_Seedance_26_LowPrice") return "seedance26";
    if (key === "T8Zhenzhen_Magi_2_Per_Task_LowPrice") return "magi-per-task";
    if (key === "T8Zhenzhen_Muse_Image_2_LowPrice") return "muse-image2";
    if (key === "T8Zhenzhen_Muse_Video_2_LowPrice") return "muse-video2";
    if (key === "T8Zhenzhen_Volc_Subtitle_Erase_LowPrice") return "volc-erase";
    if (key === "T8Zhenzhen_Kling_V4_Long_Image_LowPrice") return "long";
    if (key === "T8Zhenzhen_Vivix_W12_LowPrice") return "vivix";
    if (key === "T8Zhenzhen_HappyWan_LowPrice") return "happywan";
    if (key === "T8Zhenzhen_PixVerse_V6_Max_LowPrice") return "pixverse";
    if (key === "T8Zhenzhen_PixVerse_V7_LowPrice") return "pixverse7";
    if (key === "T8Zhenzhen_Ideogram_46_LowPrice") return "ideogram46";
    if (key === "T8Zhenzhen_Kling_45_Preview_LowPrice") return "kling45";
    if (key === "T8Zhenzhen_Flux_31_Image_LowPrice") return "flux31";
    if (key === "T8Zhenzhen_Flux_31_Video_LowPrice") return "flux31video";
    if (key === "T8Zhenzhen_Seedance_20_Discount_LowPrice") return "discount20";
    if (key === "T8Zhenzhen_Seedance_25_Discount_LowPrice") return "discount25";
    if (key === "T8Zhenzhen_NB_3_LowPrice" || key === "T8Zhenzhen_Nano_Banana_3_Workshop" || key === "T8Zhenzhen_NB_3_Discount_LowPrice") return "nb3";
    if (key === "T8Zhenzhen_Miora_3D_LowPrice") return "miora";
    if (key === "T8Zhenzhen_HeyGen_Avatar_6_LowPrice") return "heygen";
    if (key === "T8Zhenzhen_Moss_Image_LowPrice") return "moss";
    if (key === "T8Zhenzhen_Hunyuan3D_36_LowPrice") return "hy36";
    if (key === "T8Zhenzhen_Seed_Audio_15_LowPrice") return "seed-audio-15";
    if (key === "Comfly_zhenzhen_image_gk_v15_lowprice") return "gk-v15";
    if (key === "T8Zhenzhen_Minimax_H3_ComfyUI_CharSwap_Token_LowPrice") return "h3-charswap";
    if (/^T8Zhenzhen_Minimax_H3_ComfyUI_.*_Token_LowPrice$/.test(key)) return "h3";
    if (/^T8Zhenzhen_Minimax_H3_(Turbo_1MP|Ref_768P|Wuxia_1440P)_LowPrice$/.test(key)) return "h3";
    return null;
};
const REFRESH = Symbol("zhenzhenNov21Refresh");

function refresh(node, kind) {
    const widget = (name) => node.widgets?.find((item) => item.name === name);
    const input = (name) => node.inputs?.find((item) => item.name === name);
    const connected = (name) => input(name)?.link != null;
    const show = (name, visible) => setZhenzhenWidgetVisible(widget(name), visible);
    const progressive = (family, enabled = true, limit = Infinity) => {
        const slots = (node.inputs ?? []).filter((slot) => new RegExp(`^${family}\\d+$`).test(slot.name));
        const index = (slot) => Number(slot.name.slice(family.length));
        const linked = slots.filter((slot) => slot.link != null);
        const last = Math.max(0, ...linked.map(index).filter((i) => i <= limit));
        for (const slot of slots) setZhenzhenInputVisible(node, slot,
            enabled && linked.length < limit && index(slot) <= Math.min(limit, last + 1));
        return linked.length > 0;
    };
    if (kind === "qwen35") {
        const mode = widget("size_mode")?.value;
        for (const name of ["width", "height", "ratio", "resolution"]) {
            const target = name === "width" || name === "height" ? "custom" : "ratio";
            show(name, connected(name) || connected("size_mode") || mode === target);
        }
        show("consistent_edit", connected("consistent_edit") || connected("model") || widget("model")?.value === "qwen-image-3.5-i2i");
        show("prompt_extend_mode", connected("prompt_extend_mode") || connected("prompt_extend") || widget("prompt_extend")?.value);
    } else if (kind === "smart-erase") {
        show("erase_hint_rules", connected("erase_hint_rules") || connected("mode") || widget("mode")?.value === "manual");
    } else if (kind === "discount26") {
        show("ratio", connected("ratio") || connected("model") || widget("model")?.value !== "seedance-2.6-discount-i2v");
    } else if (kind === "subq") {
        progressive("image", true, 16);
    } else if (kind === "inworld") {
        show("instructions", connected("model") || connected("instructions") || widget("model")?.value !== "inworld-tts-2-flash");
    } else if (kind === "seedance26-discount") {
        const flash = !connected("model") && widget("model")?.value === "seedance-2.6-flash-lowprice";
        progressive("image", true, flash ? 10 : 30);
        progressive("video", true, flash ? 5 : 10);
        progressive("audio", true, flash ? 5 : 10);
    } else if (kind === "seedance26") {
        const model = widget("model")?.value ?? "";
        const linked = connected("model");
        const flash = !linked && model.includes("-flash-");
        const global = linked || model.includes("-global-");
        const frame = !linked && model.endsWith("-i2v");
        const multi = linked || model.endsWith("-multi");
        progressive("image", frame || multi, frame ? 2 : flash ? 10 : 30);
        progressive("video", multi, flash ? 5 : 10);
        progressive("audio", multi, flash ? 5 : 10);
        const reference = widget("reference_task")?.value;
        const linkedRef = connected("reference_task");
        show("reference_task", multi);
        show("image_urls", frame || multi);
        show("video_urls", multi);
        show("audio_urls", multi);
        show("ratio", !frame && (!multi || linkedRef || !["extend", "edit"].includes(reference)));
        show("seconds", !multi || linkedRef || reference !== "edit");
        show("api_seed", global);
        show("return_last_frame", global);
        const choices = (name, values, fallback) => {
            const w = widget(name);
            if (!w?.options || connected(name)) return;
            w.options.values = values;
            if (!values.includes(w.value)) w.value = fallback;
        };
        choices("resolution", flash ? (global ? ["720p", "480p", "native1080p"] : ["720p", "480p", "1080p"]) : ["720p", "1080p", "4k", "native1080p", "native4k"], "720p");
        const explicit = Array.from({length:27}, (_,i) => i+4);
        choices("seconds", (flash && !global) || (multi && reference === "extend" && !linkedRef) ? explicit : [-1, ...explicit], 5);
        choices("reference_task", global ? ["auto", "reference", "extend", "edit"] : ["auto", "reference", "extend"], "auto");
    } else if (kind === "magi-per-task") {
        progressive("image", true, 10);
        progressive("video", true, 5);
        progressive("audio", true, 3);
    } else if (kind === "muse-image2" || kind === "muse-video2") {
        const frame = kind === "muse-video2" && !connected("generation_type") && widget("generation_type")?.value === "frame";
        progressive("image", true, frame ? 1 : 10);
    } else if (kind === "volc-erase") {
        const advanced = connected("mode") || widget("mode")?.value === "high_precision";
        show("erase_type", advanced);
        show("encode_mode", advanced);
    } else if (kind === "long") {
        const webpage = widget("skill")?.value === "webpage";
        progressive("image", !webpage || connected("skill"));
        for (const name of ["style_image", "subject_image"]) {
            setZhenzhenInputVisible(node, input(name), webpage || connected("skill"));
        }
        show("length", !webpage || connected("skill"));
    } else if (kind === "vivix") {
        const mode = widget("generation_type")?.value;
        const linkedMode = connected("generation_type");
        progressive("image", linkedMode || mode !== "text", !linkedMode && mode === "frame" ? 2 : 8);
        show("image_urls", linkedMode || mode !== "text" || connected("image_urls"));
        for (const family of ["video", "audio"]) {
            const reference = linkedMode || mode === "auto" || mode === "reference";
            progressive(family, reference, 4);
            show(family + "_urls", reference || connected(family + "_urls"));
        }
    } else if (kind === "happywan") {
        const model = String(widget("model")?.value ?? "");
        const external = connected("model");
        const reference = external || model.endsWith("-r2v");
        const framed = model.endsWith("-i2v");
        const edit = reference && widget("reference_task_type")?.value === "edit";
        const prime = external || model.includes("-prime-");
        const autoSelected = widget("duration_mode")?.value === "auto";
        const populated = (name) => connected(name) || Boolean(String(widget(name)?.value ?? "").trim());
        progressive("image", reference || framed, reference ? 50 : 2);
        progressive("video", reference, 10);
        progressive("audio", reference, 10);
        show("image_urls", reference || framed || populated("image_urls"));
        show("video_urls", reference || populated("video_urls"));
        show("audio_urls", reference || populated("audio_urls"));
        show("reference_task_type", reference || connected("reference_task_type"));
        show("duration_mode", ((prime || autoSelected) && !edit) || connected("duration_mode"));
        show("seconds", (!edit && !(prime && autoSelected)) || connected("seconds") || connected("duration_mode") || connected("reference_task_type"));
    } else if (kind === "pixverse") {
        const i2v = String(widget("model")?.value ?? "").endsWith("-i2v");
        setZhenzhenInputVisible(node, input("image1"), i2v || connected("model"));
        show("image_url", i2v || connected("model") || connected("image_url"));
        show("ratio", !i2v || connected("model") || connected("ratio"));
    } else if (kind === "pixverse7") {
        const mode = connected("generation_type") ? "auto" : widget("generation_type")?.value;
        progressive("image", mode !== "text", mode === "frame" ? 1 : 30);
        for (const family of ["video", "audio"]) progressive(family, mode !== "text" && mode !== "frame", 5);
        show("ratio", mode !== "frame" || connected("ratio"));
    } else if (kind === "ideogram46") {
        progressive("image", true, 6);
    } else if (kind === "kling45") {
        const external = connected("model");
        const i2v = String(widget("model")?.value ?? "").endsWith("-i2v");
        const reference = widget("generation_type")?.value === "reference";
        const dynamic = external || connected("generation_type");
        show("watermark", connected("watermark"));
        show("generation_type", i2v || dynamic);
        setZhenzhenInputVisible(node, input("first_frame"), dynamic || (i2v && !reference));
        setZhenzhenInputVisible(node, input("last_frame"), dynamic || (i2v && !reference));
        progressive("image", dynamic || (i2v && reference), 9);
        show("ratio", !i2v || dynamic || reference || connected("ratio"));
    } else if (kind === "flux31") {
        progressive("image", true, 10);
    } else if (kind === "discount20" || kind === "discount25") {
        const model = String(widget("model")?.value ?? "");
        const external = connected("model");
        const framed = !external && model.endsWith("-i2v");
        const multi = external || model.endsWith("-multi");
        const total = kind === "discount20" ? 12 : 50;
        const families = ["image", "video", "audio"];
        const familyCounts = families.map((family) => (node.inputs ?? [])
            .filter((slot) => new RegExp("^" + family + "[0-9]+$").test(slot.name) && slot.link != null).length);
        const remaining = Math.max(0, total - familyCounts.reduce((sum, n) => sum + n, 0));
        const maxima = kind === "discount20" ? [9, 3, 3] : [30, 10, 10];
        for (const [i, family] of families.entries()) {
            const isFirstLast = family === "image" && framed;
            progressive(family, multi || isFirstLast, isFirstLast ? 2 : Math.min(maxima[i], familyCounts[i] + remaining));
        }
        show("ratio", !framed || connected("ratio"));
    } else if (kind === "flux31video") {
        const mode = connected("generation_type") ? "auto" : widget("generation_type")?.value;
        const families = ["image", "video", "audio"];
        const counts = families.map((family) => {
            const sockets = (node.inputs ?? []).filter((slot) => new RegExp(`^${family}\\d+$`).test(slot.name) && slot.link != null).length;
            const direct = String(widget(family + "_urls")?.value ?? "").split(/\r?\n/).filter((url) => url.trim()).length;
            return [sockets, direct];
        });
        const remaining = Math.max(0, 8 - counts.reduce((sum, [linked, urls]) => sum + linked + urls, 0));
        for (const [index, family] of families.entries()) {
            const enabled = mode !== "text" && (mode !== "frame" || family === "image");
            const field = family + "_urls";
            const [linked, urls] = counts[index];
            progressive(family, enabled, mode === "frame" ? Math.max(0, 1 - urls) : linked + remaining);
            show(field, (enabled && (mode === "frame" ? linked === 0 : remaining > 0)) || urls > 0 || connected(field));
        }
    } else if (kind === "nb3") {
        progressive("image", true, 14);
    } else if (kind === "gk-v15") {
        progressive("image", widget("model")?.value === "zhenzhen-image-gk-v15-edit" || connected("model"));
    } else if (kind === "moss") {
        const jc = widget("model")?.value === "moss-image-jc";
        const externalModel = connected("model");
        setZhenzhenInputVisible(node, input("image1"), !jc || externalModel);
        show("resolution", jc || externalModel || connected("resolution"));
    } else if (kind === "hy36") {
        const image = widget("model")?.value === "hunyuan3d-v3.6-image-to-3d";
        const anyModel = connected("model");
        const texture = widget("generate_type")?.value !== "Geometry" || connected("generate_type");
        progressive("image", image || anyModel);
        for (const name of ["prompt", "style"]) show(name, !image || anyModel || connected(name));
        show("views", image || anyModel || connected("views"));
        for (const name of ["enable_pbr", "texture_resolution", "texture_format", "seamless_texture"])
            show(name, texture || connected(name));
        for (const name of ["bake_lighting", "ao_strength"])
            show(name, ((image || anyModel) && texture) || connected(name));
    } else if (kind === "seed-audio-15") {
        const voice = String(widget("model")?.value ?? "").endsWith("-video-voice-over");
        const anyModel = connected("model");
        setZhenzhenInputVisible(node, input("video"), voice || anyModel);
        setZhenzhenInputVisible(node, input("image1"), !voice || anyModel);
        progressive("audio");
        show("video_url", voice || anyModel || connected("video_url"));
    } else if (kind === "h3" || kind === "h3-charswap") {
        for (const family of ["image", "audio", "video"]) {
            progressive(family, true, kind === "h3-charswap" && family === "image" ? 3 : Infinity);
        }
        if (widget("duration_mode")) {
            const frames = widget("duration_mode").value === "frames";
            show("seconds", !frames || connected("duration_mode"));
            show("frames", frames || connected("duration_mode"));
        }
    } else if (kind === "heygen") {
        const driven = connected("audio") || Boolean(String(widget("audio_url")?.value ?? "").trim());
        show("prompt", !driven);
        show("voice", !driven);
    } else if (kind === "miora") {
        const hasImage = progressive("image");
        show("prompt", !hasImage);
        show("enable_pbr", widget("generate_type")?.value !== "geometry" || connected("generate_type"));
    }
    resizeZhenzhenNode(node, kind === "moss" ? 320 : 500);
}

function install(node, kind) {
    if (node[REFRESH]) return;
    let frame;
    node[REFRESH] = () => {
        if (frame != null) cancelAnimationFrame(frame);
        frame = requestAnimationFrame(() => { frame = null; refresh(node, kind); });
    };
    for (const name of ["skill", "duration_mode", "audio_url", "generate_type", "generation_type", "reference_task_type",
        ...(["volc-erase", "smart-erase"].includes(kind) ? ["mode"] : []),
        ...(kind === "qwen35" ? ["model", "size_mode", "prompt_extend"] : []),
        ...(kind === "discount26" ? ["model"] : []),
        ...(kind === "seedance26" ? ["model", "reference_task"] : []),
        ...(kind === "flux31video" ? ["image_urls", "video_urls", "audio_urls"] : []),
        ...(["inworld", "seedance26-discount", "gk-v15", "moss", "hy36", "seed-audio-15", "pixverse", "happywan", "discount20", "discount25", "kling45"].includes(kind) ? ["model"] : [])]) {
        const widget = node.widgets?.find((item) => item.name === name);
        if (!widget) continue;
        const previous = widget.callback;
        widget.callback = function (...args) {
            const result = previous?.apply(this, args);
            node[REFRESH]();
            return result;
        };
    }
    node[REFRESH]();
}

app.registerExtension({
    name: "ComfyuiZhenzhen.NovemberLongImageVideo3D",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        const kind = kindOf(nodeData.name);
        if (!kind) return;
        const created = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function (...args) {
            const result = created?.apply(this, args);
            install(this, kind);
            return result;
        };
        for (const hook of ["onConfigure", "onConnectionsChange", "onAfterGraphConfigured"]) {
            const previous = nodeType.prototype[hook];
            nodeType.prototype[hook] = function (...args) {
                const result = previous?.apply(this, args);
                this[REFRESH]?.();
                return result;
            };
        }
    },
    async nodeCreated(node) {
        const kind = kindOf(node.comfyClass ?? node.constructor?.comfyClass ?? node.type);
        if (kind) install(node, kind);
    },
});
