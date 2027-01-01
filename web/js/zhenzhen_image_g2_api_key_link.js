import { app } from "../../../scripts/app.js";

const LOW_PRICE_NODE_NAMES = new Set([
    "T8Zhenzhen_Qwen_Audio_4_TTS_LowPrice",
    "T8Zhenzhen_Qwen_Audio_4_ASR_LowPrice",
    "T8Zhenzhen_Qwen_Image_35_LowPrice",
    "T8Zhenzhen_Drama_Script_LowPrice",
    "T8Zhenzhen_Smart_Erase_LowPrice",
    "T8Zhenzhen_Astra_FI_LowPrice",
    "T8Zhenzhen_H3_Dasiwa_Avatar_LowPrice",
    "T8Zhenzhen_Everworld_Omni_1_LowPrice",
    "T8Zhenzhen_H3_Dasiwa_V6_LowPrice",
    "T8Zhenzhen_H3_Singularity_V3_LowPrice",
    "T8Zhenzhen_H3_Video_Edit_LowPrice",
    "T8Zhenzhen_Magi_25_LowPrice",
    "T8Zhenzhen_Seedance_26_Discount_T2V_I2V_LowPrice",
    "T8Zhenzhen_MJ_25D_LowPrice",
    "T8Zhenzhen_YuE2_V2_LowPrice",
    "T8Zhenzhen_Qwen_2511_Tryon_LowPrice",
    "T8Zhenzhen_IndexTTS2_LowPrice",
    "T8Zhenzhen_VoxCPM2_LowPrice",
    "T8Zhenzhen_Seedance_25_LowPrice",
    "T8Zhenzhen_Character_Card_LowPrice",
    "T8Zhenzhen_H3_SelfLift_Avatar_LowPrice",
    "T8Zhenzhen_H3_SelfLift_Scene_LowPrice",
    "T8Zhenzhen_H3_Audio_LowPrice",
    "T8Zhenzhen_H3_Character_Swap_LowPrice",
    "T8Zhenzhen_H3_Continue_LowPrice",
    "T8Zhenzhen_H3_Person_Swap_LowPrice",
    "T8Zhenzhen_H3_SelfLift_Dual_LowPrice",
    "T8Zhenzhen_H3_SelfLift_MV_LowPrice",
    "T8Zhenzhen_Wan_Animate_Dance_LowPrice",
    "T8Zhenzhen_Wan_Animate_Motion_LowPrice",
    "T8Zhenzhen_Anime_To_Photo_LowPrice",
    "T8Zhenzhen_Flux_2_Klein_Inpaint_LowPrice",
    "T8Zhenzhen_MOSS_Guanlan_LowPrice",
    "T8Zhenzhen_DepthCrafter_LowPrice",
    "T8Zhenzhen_H3_Tudou_Drama_LowPrice",
    "T8Zhenzhen_MOSS_Krea2_LowPrice",
    "T8Zhenzhen_Text_Embeddings_LowPrice",
    "T8Zhenzhen_Aliyun_Video_Superres_LowPrice",
    "T8Zhenzhen_Inworld_STT_LowPrice",
    "T8Zhenzhen_Inworld_TTS2_LowPrice",
    "T8Zhenzhen_SubQ_Snap_13_LowPrice",
    "T8Zhenzhen_Voxtral_Transcribe_31_LowPrice",
    "T8Zhenzhen_Voxtral_TTS_31_LowPrice",
    "T8Zhenzhen_RMBG3_LowPrice",
    "T8Zhenzhen_BEN3_LowPrice",
    "T8Zhenzhen_FlashVSR_Plus_2K_LowPrice",
    "T8Zhenzhen_RelayVSR_X2_LowPrice",
    "T8Zhenzhen_HappyWan_LowPrice",
    "T8Zhenzhen_Kandinsky_ImageSR_2_LowPrice",
    "T8Zhenzhen_Vivix_W12_LowPrice",
    "T8Zhenzhen_PixVerse_V6_Max_LowPrice",
    "T8Zhenzhen_Flux_31_Image_LowPrice",
    "T8Zhenzhen_NB_3_LowPrice",
    "T8Zhenzhen_Minimax_H3_CharSwap_Fast_Token_LowPrice",
    "T8Zhenzhen_NB_3_Layer_Decomposition_LowPrice",
    "T8Zhenzhen_NB_3_Discount_LowPrice",
    "T8Zhenzhen_LTX_Subtitle_Watermark_Remove_LowPrice",
    "T8Zhenzhen_Flux_31_Video_LowPrice",
    "T8Zhenzhen_Seedance_20_Discount_LowPrice",
    "T8Zhenzhen_Seedance_25_Discount_LowPrice",
    "T8Zhenzhen_NB_3_Layer_Decomposition_Discount_LowPrice",
    "T8Zhenzhen_PixVerse_V7_LowPrice",
    "T8Zhenzhen_Ideogram_46_LowPrice",
    "T8Zhenzhen_Kling_45_Preview_LowPrice",
    "T8Zhenzhen_Kling_45_Draft_To_Video_LowPrice",
    "T8Zhenzhen_Miaoshou_Segment_Video_LowPrice",
    "T8Zhenzhen_Seedance_26_LowPrice",
    "T8Zhenzhen_ComfyUI_Moss_Portrait_LowPrice",
    "T8Zhenzhen_ComfyUI_Wonder_35_LowPrice",
    "T8Zhenzhen_Seedance_26_Discount_LowPrice",
    "T8Zhenzhen_Lyria_4_LowPrice",
    "T8Zhenzhen_Magi_2_Per_Task_LowPrice",
    "T8Zhenzhen_StepAudio_3_ASR_Max_LowPrice",
    "T8Zhenzhen_StepAudio_3_TTS_LowPrice",
    "T8Zhenzhen_Gemini_Decision_LowPrice",
    "T8Zhenzhen_Muse_Image_2_LowPrice",
    "T8Zhenzhen_Muse_Video_2_LowPrice",
    "T8Zhenzhen_Volc_Subtitle_Erase_LowPrice",
    "T8Zhenzhen_Recraft_V2_LowPrice",
    "T8Zhenzhen_MAI_Transcribe_25_LowPrice",
    "T8Zhenzhen_Anima_V1_T2I_LowPrice",
    "T8Zhenzhen_Anima_Base_T2I_LowPrice",
    "T8Zhenzhen_Hunyuan3D_36_LowPrice",
    "T8Zhenzhen_Seed_Audio_15_LowPrice",
    "T8Zhenzhen_Seed_Audio_15_Separation_LowPrice",
    "T8Zhenzhen_Seed_Audio_15_Dubbing_LowPrice",
    "T8Zhenzhen_Magi_2_Video_LowPrice",
    "T8Zhenzhen_Kling_V4_Long_Image_LowPrice",
    "T8Zhenzhen_Gemini_25_TTS_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_Max_10020_Token_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_Max_10021_Token_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_CharSwap_Token_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_Digital_Human_Token_LowPrice",
    "T8Zhenzhen_HeyGen_Avatar_6_LowPrice",
    "T8Zhenzhen_Miora_3D_LowPrice",
    "T8Zhenzhen_Kling_V4_Image_LowPrice",
    "T8Zhenzhen_MAI_Image_27_LowPrice",
    "T8Zhenzhen_Qwen_Audio_31_TTS_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_CharSwap_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_Wuxi_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_Max_10020_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_Max_10021_LowPrice",
    "T8Zhenzhen_Minimax_H3_Turbo_1MP_LowPrice",
    "T8Zhenzhen_Minimax_H3_Ref_768P_LowPrice",
    "T8Zhenzhen_Minimax_H3_Wuxia_1440P_LowPrice",
    "T8Zhenzhen_Doubao_Seed_TTS_20_LowPrice",
    "T8Zhenzhen_Seed_TTS_30_LowPrice",
    "T8Zhenzhen_Minimax_H3_ComfyUI_Max_LowPrice",
    "T8Zhenzhen_Minimax_H3_Image_LowPrice",
    "T8Zhenzhen_Qwen_Image_21_Turbo_LowPrice",
    "T8Zhenzhen_Seedream_55_Image_LowPrice",
    "T8Zhenzhen_Seedream_55_Layers_LowPrice",
    "T8Zhenzhen_Seedance_25_Draft_To_Video_LowPrice",
    "T8Zhenzhen_Tripo_Generate_LowPrice",
    "T8Zhenzhen_Tripo_Generate35_LowPrice",
    "T8Zhenzhen_Tripo_Texture_LowPrice",
    "T8Zhenzhen_Tripo_Retopology_LowPrice",
    "T8Zhenzhen_Tripo_Mesh_LowPrice",
    "T8Zhenzhen_Tripo_Convert_LowPrice",
    "T8Zhenzhen_Tripo_Splat_LowPrice",
    "Comfly_seedance2_low_price",
    "Comfly_seedance25_standard_low_price",
    "Comfly_sd2_seedream_v5_pro_lowprice",
    "Comfly_seedream_v5_pro_layer_decomposition_lowprice",
    "Comfly_zhenzhen_image_g2_lowprice",
    "Comfly_zhenzhen_image_g_v2_lowprice",
    "T8Zhenzhen_Image_G25_LowPrice",
    "T8Zhenzhen_Image_G25_Official",
    "T8Zhenzhen_Image_G26_LowPrice",
    "T8Zhenzhen_Z_Image_T2I_LowPrice",
    "T8Zhenzhen_Krea_V3_Image_LowPrice",
    "T8Zhenzhen_Hitem3D_V2_LowPrice",
    "T8Zhenzhen_Hitem3D_Portrait_21_LowPrice",
    "T8Zhenzhen_Meshy_6_Global_LowPrice",
    "Comfly_zhenzhen_image_nb_lowprice",
    "Comfly_zhenzhen_video_g_omni_flash_lowprice",
    "Comfly_zhenzhen_video_g_omni_flash_lowprice_v2",
    "Comfly_zhenzhen_video_g_omni_1_1_flash_lowprice",
    "Comfly_hunyuan3d_v3_1_lowprice",
    "Comfly_zhenzhen_image_gk_v2_segment_lowprice",
    "Comfly_zhenzhen_image_gk_v2_region_edit_lowprice",
    "Comfly_zhenzhen_video_gk_v15_lowprice",
    "Comfly_zhenzhen_video_v31_lowprice",
    "Comfly_whisper_1_lowprice",
    "Comfly_zhenzhen_image_gk_v15_lowprice",
    "Comfly_happyhorse_1_1_lowprice",
    "Comfly_wan_2_7_spicy_i2v_lowprice",
    "Comfly_wan_3_0_video_lowprice",
    "Comfly_kling_video_lowprice",
    "Comfly_kling_o3_edit_lowprice",
    "Comfly_hailuo_2_3_video_lowprice",
    "Comfly_hailuo_h3_video_lowprice",
    "T8Zhenzhen_MiniMax_H3_V2_Video_LowPrice",
    "Comfly_hailuo_h3_max_video_lowprice",
    "Comfly_flux3_video_lowprice",
    "Comfly_minimax_h3_ow_video_lowprice",
    "Comfly_minimax_h3_ow_fast_video_lowprice",
    "Comfly_minmax_h3_context_ir_lowprice",
    "Comfly_vidu_q3_video_lowprice",
    "Comfly_vidu_q3_short_play_lowprice",
    "Comfly_fashvsr_video_upscale_lowprice",
    "T8Zhenzhen_VOSR2_Image_Upscale_LowPrice",
    "T8Zhenzhen_VOSR2_Video_Upscale_LowPrice",
    "Comfly_zhenzhen_upscaler_lowprice",
    "Comfly_doubao_seed_audio_1_0_lowprice",
    "Comfly_qwen_image_3_0_lowprice",
    "T8Zhenzhen_Qwen_Image_Global_21_LowPrice",
    "T8Zhenzhen_Animate_Motion_Transfer_LowPrice",
    "T8Zhenzhen_NB_21_LowPrice",
    "T8Zhenzhen_Flux_3_Image_LowPrice",
    "T8Zhenzhen_Vidu_Q4_Preview_LowPrice",
    "T8Zhenzhen_Topaz_Video_Upscale_LowPrice",
    "T8Zhenzhen_MAI_Image_26_LowPrice",
    "T8Zhenzhen_Moss_Image_LowPrice",
    "T8Zhenzhen_Motion_Video_LowPrice",
    "T8Zhenzhen_HY_Image_35_Preview_LowPrice",
    "T8Zhenzhen_Muse_Image_LowPrice",
    "T8Zhenzhen_Muse_Video_LowPrice",
    "T8Zhenzhen_Flux_3_Image_Variants_LowPrice",
    "T8Zhenzhen_Kling_V4_T2V_LowPrice",
    "T8Zhenzhen_Kling_V4_I2V_LowPrice",
    "T8Zhenzhen_Kling_V4_Omni_LowPrice",
    "T8Zhenzhen_Video_G_Omni_12_Flash_LowPrice",
    "T8Zhenzhen_Kling_V4_Custom_Element_LowPrice",
    "T8Zhenzhen_Kling_V4_Custom_Voice_LowPrice",
    "T8Zhenzhen_NB_Dual_LowPrice",
    "T8Zhenzhen_Doubao_Voice_Clone_ICL_LowPrice",
    "Comfly_suno_music_lowprice",
    "Comfly_zhenzhen_image_gk_v2_lowprice",
    "Comfly_zhenzhen_image_gk_v2_edit_lowprice",
    "Comfly_wan_2_7_global_image_lowprice",
    "Comfly_qwen3_tts_lowprice",
    "Comfly_minimax_audio_lowprice",
    "Comfly_mureka_bgm_lowprice",
    "Comfly_flowmusic_lowprice",
    "Comfly_midjourney_lowprice",
]);

const WORKSHOP_NODE_NAMES = new Set([
    "OpenAI_Sora_API_Plus",
    "OpenAI_Sora_API",
    "Comfly_Mj",
    "Comfly_upload",
    "Comfly_Mju",
    "Comfly_Mjv",
    "Comfly_Mj_swap_face",
    "Comfly_kling_text2video",
    "Comfly_kling_image2video",
    "Comfly_kling_multi_image2video",
    "Comfly_video_extend",
    "Comfly_lip_sync",
    "ComflyGeminiAPI",
    "ComflySeededit",
    "ComflyChatGPTApi",
    "Comfly_sora2_openai",
    "Comfly_veo_omini",
    "Comfly_sora2",
    "Comfly_sora2_chat",
    "Comfly_sora2_character",
    "Comfly_sora2_new",
    "ComflyJimengApi",
    "Comfly_gpt_image_1_edit",
    "Comfly_gpt_image_1",
    "Comfly_gpt_image_2",
    "Comfly_gpt_image_2_S2A",
    "ComflyJimengVideoApi",
    "Comfly_Flux_Kontext",
    "Comfly_Flux_Kontext_Edit",
    "Comfly_Flux_Kontext_bfl",
    "Comfly_Flux_2_Pro",
    "Comfly_Flux_2_Flex",
    "Comfly_Flux_2_Max",
    "Comfly_Googel_Veo3",
    "Comfly_Googel_Veo3_Lite",
    "ComflyGeminiTextOnly",
    "Comfly_mj_video",
    "Comfly_mj_video_extend",
    "Comfly_qwen_image",
    "Comfly_qwen_image_edit",
    "Comfly_Doubao_Seedream",
    "Comfly_Doubao_Seedream_4",
    "Comfly_Doubao_Seedream_4_5",
    "Comfly_Doubao_Seededit",
    "Comfly_MiniMax_video",
    "Comfly_suno_description",
    "Comfly_suno_lyrics",
    "Comfly_suno_custom",
    "Comfly_suno_upload",
    "Comfly_suno_upload_extend",
    "Comfly_suno_cover",
    "Comfly_vidu_img2video",
    "Comfly_vidu_text2video",
    "Comfly_vidu_ref2video",
    "Comfly_vidu_start-end2video",
    "Comfly_nano_banana",
    "Comfly_nano_banana_fal",
    "Comfly_nano_banana_edit",
    "Comfly_nano_banana2_edit",
    "Comfly_nano_banana2_edit_S2A",
    "Comfly_gemini_3_1_flash_image_edit_S2A",
    "Comfly_Z_image_turbo",
    "ComflyGrok3VideoApi",
    "ComflyGrok3VideoApi30S",
    "Comfly_grok_image",
    "Comfly_LLm_API",
    "Comfly_Doubao_Seedance2_0",
    "Comfly_Doubao_Seedance2_0_Asset",
    "Comfly_gpt_image_2_official",
    "Comfly_gpt_image_2_official_ratio",
    "T8Zhenzhen_GPT_Image_2_5_Workshop",
    "T8Zhenzhen_GPT_Image_2_6_Workshop",
    "T8Zhenzhen_Nano_Banana_3_Workshop",
    "Comfly_gpt_image_2_fal",
    "Comfly_veo3_1_fal",
    "Comfly_seedance2_fal",
    "Comfly_nano_banana_pro_fal",
    "Comfly_nano_banana_2_fal",
    "Comfly_grok_video_fal",
    "Comfly_grok_video_1_5",
    "Comfly_grok_video_1_5_fal",
    "Comfly_sora2_fal",
    "Comfly_gpt_image_2_official_ratio_stable",
    "Comfly_seedream_v5_fal",
    "Comfly_seedream_v5_pro",
    "Comfly_ideogram_v4_fal",
    "Comfly_mai_image_2_5_fal",
    "Comfly_cosmos_3_super_fal",
    "Comfly_hyper3d_rodin_v2_5_fal",
    "Comfly_krea_v2_fal",
    "Comfly_flux_pro_vto_fal",
    "Comfly_heygen_avatar5_fal",
    "Comfly_heygen_avatar4_i2v_fal",
    "Comfly_recraft_v4_1_fal",
    "Comfly_topaz_upscale_fal",
    "Comfly_sonilo_video_to_music_fal",
    "Comfly_mai_image_2_5_edit_fal",
    "Comfly_seed_speech_tts_v2_fal",
    "Comfly_minimax_speech_2_8_fal",
    "Comfly_lyria2_fal",
    "Comfly_bria_fibo_edit_fal",
    "Comfly_grok_video_tools_fal",
    "Comfly_pixverse_v6_fal",
    "Comfly_creatify_aurora_fal",
    "Comfly_veed_fabric_1_0_fal",
    "Comfly_hunyuan_3d_v3_1_pro_fal",
    "Comfly_trellis_2_fal",
    "Comfly_bernini_r_video_fal",
    "Comfly_bernini_r_edit_image_fal",
    "Comfly_luma_ray_v3_2_fal",
    "Comfly_luma_uni_1_v1_fal",
    "Comfly_bria_video_background_removal_v3_fal",
    "Comfly_nemotron_asr_multilingual_fal",
    "Comfly_bria_genfill_v2_fal",
    "Comfly_luma_ray_v3_2_video_to_video_fal",
    "Comfly_pixelcut_video_background_removal_fal",
    "Comfly_sensenova_u1_infographic_fal",
    "Comfly_kling_video_v3_turbo_fal",
    "Comfly_zonos2_fal",
    "Comfly_boogu_image_fal",
]);

const CHANNELS = Object.freeze({
    lowPrice: Object.freeze({
        label: "贞贞的平价小屋APIKEY获取",
        url: "https://api.seedance.nz/sign-up?aff=5f4w",
    }),
    workshop: Object.freeze({
        label: "贞贞的AI工坊APIKEY获取",
        url: "https://ai.t8star.org/register?aff=dP7j",
    }),
});

const BUTTON_MARKER = "zhenzhenApiKeyAcquisitionLink";
const SERIALIZE_GUARD_MARKER = "zhenzhenApiKeySerializeGuard";
const CONFIGURE_GUARD_MARKER = "zhenzhenApiKeyConfigureGuard";
const LEGACY_BUTTON_MARKERS = Object.freeze([
    "zhenzhenImageG2ApiKeyLink",
    "zhenzhenGptImage25ApiKeyLink",
]);

function originalNodeName(name) {
    const prefix = "ComflyConcurrent_";
    const suffix = "_Submit";
    const value = String(name ?? "");
    if (value.startsWith(prefix) && value.endsWith(suffix)) {
        return value.slice(prefix.length, -suffix.length);
    }
    return value;
}

function channelForNodeName(name) {
    const originalName = originalNodeName(name);
    if (LOW_PRICE_NODE_NAMES.has(originalName)) {
        return CHANNELS.lowPrice;
    }
    if (WORKSHOP_NODE_NAMES.has(originalName)) {
        return CHANNELS.workshop;
    }
    return null;
}

function isApiKeyButton(widget) {
    return Boolean(
        widget?.[BUTTON_MARKER]
        || LEGACY_BUTTON_MARKERS.some((marker) => widget?.[marker]),
    );
}

function apiKeyButton(node) {
    return node.widgets?.find(isApiKeyButton) ?? null;
}

function removeButtonFromSerializedWidgets(node, serializedNode) {
    const button = apiKeyButton(node);
    const index = button ? node.widgets?.indexOf(button) ?? -1 : -1;
    if (index >= 0 && Array.isArray(serializedNode?.widgets_values)) {
        serializedNode.widgets_values.splice(index, 1);
    }
}

function installSerializationGuard(node) {
    if (node[SERIALIZE_GUARD_MARKER]) {
        return;
    }
    const originalOnSerialize = node.onSerialize;
    node.onSerialize = function (serializedNode) {
        const result = originalOnSerialize?.apply(this, arguments);
        removeButtonFromSerializedWidgets(this, serializedNode);
        return result;
    };
    node[SERIALIZE_GUARD_MARKER] = true;
}

function ensureButtonFits(node) {
    const computed = node.computeSize?.();
    if (!computed || !node.size) {
        return;
    }
    const width = Number(node.size[0]) || Number(computed[0]) || 320;
    const currentHeight = Number(node.size[1]) || 0;
    const requiredHeight = Number(computed[1]) || currentHeight;
    if (requiredHeight > currentHeight) {
        node.setSize?.([width, requiredHeight]);
    }
    node.setDirtyCanvas?.(true, true);
}

function installConfigureGuard(node) {
    if (node[CONFIGURE_GUARD_MARKER]) {
        return;
    }
    const originalOnConfigure = node.onConfigure;
    node.onConfigure = function () {
        const result = originalOnConfigure?.apply(this, arguments);
        ensureButtonFits(this);
        return result;
    };
    node[CONFIGURE_GUARD_MARKER] = true;
}

function installApiKeyButton(node, channel) {
    let button = apiKeyButton(node);
    if (!button) {
        button = node.addWidget("button", channel.label, null, () => {
            window.open(channel.url, "_blank", "noopener,noreferrer");
        });
    }
    button.name = channel.label;
    button.label = channel.label;
    button.callback = () => {
        window.open(channel.url, "_blank", "noopener,noreferrer");
    };
    button.options = { ...(button.options ?? {}), serialize: false };
    button.serialize = false;
    button.serializeValue = () => undefined;
    button[BUTTON_MARKER] = true;
    installSerializationGuard(node);
    installConfigureGuard(node);
    ensureButtonFits(node);
    return button;
}

app.registerExtension({
    name: "ComfyuiZhenzhen.ApiKeyLinks",
    nodeCreated(node) {
        const channel = channelForNodeName(node?.comfyClass ?? node?.type);
        if (channel) {
            installApiKeyButton(node, channel);
        }
    },
});
