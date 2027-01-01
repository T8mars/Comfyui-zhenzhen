
# ComfyUI_zhenzhen

## 入口导航

| 入口 | 适合用户 | 说明 | 打开 |
| --- | --- | --- | --- |
| 贞贞的平价AI小铺（国内版） | 国内用户、国内模型优先 | 主要调用国内模型，非盈利站点，仅保留 5-10% 网站维护费用；国内模型价格约为海外版的 7.5-8 折。 | <a href="https://api.seedance.nz/sign-up?aff=5f4w"><kbd>进入国内版平价AI小铺</kbd></a> |
| 贞贞的AI工坊（海外版） | 海外用户、海外模型优先 | 主要调用海外模型，也包含国内模型；整体成本更高，国内模型价格没有国内版优势。 | <a href="https://ai.t8star.org/register?aff=dP7j"><kbd>进入海外版AI工坊</kbd></a> |
| RunningHub APIKEY（国内版） | 需要适配更多 AI 应用的国内用户 | 适配更多 AI 应用，并可体验最新模型。 | <a href="https://www.runninghub.cn/user-center/1819214514410942465/webapp?inviteCode=rh-v1121"><kbd>获取国内版 APIKEY</kbd></a> |
| RunningHub APIKEY（海外版） | 海外模型、更宽松审核场景 | 审核更宽松，支持海外模型。 | <a href="https://www.runninghub.ai/user-center/1907375370302308353/webapp?inviteCode=rh-v1121"><kbd>获取海外版 APIKEY</kbd></a> |

# 👋🏻 Welcome to Zhenzhen

<img src="https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/1.png" width="30%" alt="My favorite girl">
My favorite girl Go YounJung

# 网站价格和宗旨：

本站开设初衷是提供平价的API给粉丝朋友玩最新的海外模型，并非盈利目的，秉承这一理念，我们的价格毛利不到10%，去掉正常缴税和人工开发维护，服务器成本后几乎没有利润，所以并非盈利性质网站，没有任何议价空间，也不支持用于商业目的的二次开发，仅服务于粉丝朋友，望理解，每个月发票数量有限，需要自己承担所有税费5-25%

# 网站使用及Api调用教程：

网站使用教程：https://ai.t8star.org/about

API调用及开发教程：https://ai.t8star.org/api-set

# 贞贞的AI工坊新手无障碍整合包(windows版本)和教程：

整合包(更新至v4.0A)：https://pan.quark.cn/s/5e948ab145e1  
youtube教程：https://www.youtube.com/watch?v=oitmGaRtYvc

# 新版节点搭建，报错自查，API调用教程：

Youtube：https://www.youtube.com/watch?v=zwpjDCMCJOY

# 贞贞的AI工坊全模型使用教程（不断更新）：

https://www.youtube.com/playlist?list=PLNYA7C10cIXdrKL7TZnMSVjoyMtKADQlh


# 更新 Update：

### 20270101（v2.6.27）

贞贞的平价 AI 小屋新增 **13 个节点、15 个模型**，其中 10 个节点提供并发提交版。原有 Midjourney 节点新增 **V9**。

- **图像与语音**：Qwen Image 3.5 支持文生图、1–10 张参考图编辑和透明 PNG；Qwen Audio 4 分别提供语音合成与识别。
- **视频生成**：新增 Magi 2.5、Everworld Omni 1、H3 Dasiwa Avatar、H3 Dasiwa V6 和 H3 Singularity V3。Seedance 2.6 Discount 使用独立节点，支持文生视频和首尾帧图生视频，不替换原有 LowPrice 节点。
- **视频处理**：新增 Drama Script 视频转剧本、Smart Erase 字幕和水印擦除、Astra FI 插帧、H3 Video Edit 视频编辑与对比输出。
- **Midjourney V9**：在 Imagine 中将 `version` 选为 `9`，速度使用 `fast`。`hd` 和 `thinking` 可同时开启。V9 仅完成离线参数与工作流验证，未实测出图。

[下载 37 份工作流及示例素材](https://github.com/T8mars/Comfyui-zhenzhen/releases/download/v2.6.27/Jan01-Workflows.zip)。包含 35 份新工作流和 2 份已有的 MJ 2.5D 示例。更新后重启 ComfyUI 并刷新页面，将示例素材放入 ComfyUI 的 `input` 目录，在 API Settings 填写平价小屋的 API Key。

### 20261228（v2.6.26）

贞贞的平价 AI 小屋新增 **MJ 2.5D 文生图** 和 **YuE2 V2 歌曲与纯音乐** 两个独立节点。

- **MJ 2.5D**（`comfyui-mj-25d`）：支持 8 种画幅比例，可调像素量和放大倍数，输出一张 PNG。提供普通和并发工作流。
- **YuE2 V2**（`comfyui-yue2-v2`）：可填写分段歌词或 ABC 乐谱，选择规划模式和时长上限。提供歌曲和纯音乐工作流，连接 Save Audio 保存 FLAC。
- **实测说明**：MJ 2.5D 已生成 PNG。YuE2 本地 FLAC 解码和保存通过，发布前的在线测试返回上游服务不可用（`provider_unavailable`，805），尚未验证在线出音。

[下载 4 个示例工作流](https://github.com/T8mars/Comfyui-zhenzhen/releases/download/v2.6.26/MJ25D-YuE2-Workflows.zip)。更新后重启 ComfyUI 并刷新页面，在 API Settings 中填写平价小屋的 API Key。

### 20261228（v2.6.25）

贞贞的平价 AI 小屋 **Nano Banana 3 标准版和低价版**均支持透明 PNG，普通节点和并发提交节点都可用。

- 将 `background` 设为 `transparent`，即可保留 PNG 原图和透明通道。普通节点在原有四个输出后新增 `mask` 和 `local_path`。
- 默认 `opaque` 不发送新参数，旧工作流无需改线。标准版新增 `8K` 分辨率选项。
- [下载两个透明 PNG 示例工作流](https://github.com/T8mars/Comfyui-zhenzhen/releases/download/v2.6.25/NB3-Transparent-Workflows.zip)。更新后请重启 ComfyUI 并刷新页面，在 API Settings 中填写平价小屋的 API Key。

### 20261226（v2.6.24）

贞贞的平价 AI 小屋新增 **19 个独立节点、15 个并发提交节点**，并更新 Kling 4.5 Preview 和 Seedance 2.6。LLM 模型列表不变。

- **Kling 4.5 Preview**：图生视频可选首尾帧或 1–9 张参考图。多图模式请选择 `reference`。480p 样片可在 14 天内仅凭样片 ID 转为 1080p，无需重传素材。旧工作流若使用 3 秒，请改为至少 4 秒。
- **Seedance**：2.6 新增 Global Flash 文生视频、首尾帧和多模态，支持 480p、720p 和原生 1080p。新增独立的 2.5 特价版节点。
- **图像**：新增 Qwen 2511 试衣、角色卡、动漫转真人、FLUX 2 Klein 局部重绘、MOSS 观澜。角色卡和动漫转真人可直接连接保存图像，分别输出 3 张和 7 张。
- **语音和视频**：新增 IndexTTS2、VoxCPM2、H3 系列 8 个节点、Wan Animate 舞蹈和动作迁移、DepthCrafter 深度视频。
- [下载 46 份工作流和 15 个示例素材](https://github.com/T8mars/Comfyui-zhenzhen/releases/download/v2.6.24/Dec26-Models-Workflows.zip)。全部[新增工作流](workflow)均通过 ComfyUI 导入、连线、提交前校验和重载检查。

**已知限制**：实测 24 个模型中有 23 个返回了可解码的结果。H3 Continue 仅独立生成通过，接入 `previous_video` 续写时，以及 H3 Person Swap 提交人物替换视频时，接口均返回 HTTP 400。这两种用法尚未跑通。

### 20261224（v2.6.23）

本次为贞贞的平价 AI 小屋新增 **9 个节点，支持 20 个模型**。原有 LLM 节点和 775 份工作流未改动。

- **图像与视频**：MiniMax H3 Turbo 土豆文武短剧支持 3–15 秒视频，最多 9 张参考图和 3 段参考音频；MOSS Krea 2 支持 1K、2K、4K 文生图；阿里云超分将视频宽高各放大 2 倍。这三个节点都有并发版。
- **文本向量**：搜索 `Embeddings`，在独立节点中选择 10 个向量模型之一。支持单段文本、逐行输入和 JSON 数组。批量输入时，以第一项为查询，输出有序向量、余弦相似度排名和最佳匹配。
- **图文决策**：SubQ Snap 1.3 支持单选、是非判断和分级评分，最多可接入 16 张图片。
- **语音**：Inworld STT 1.5 支持逐词时间戳，Voxtral Mini / Small Transcribe 3.1 支持分段时间戳。Inworld TTS 2 / Flash 提供 499 个音色，Voxtral Mini TTS 3.1 提供 66 个音色。
- 20 个模型的 21 次 API 实测均成功，SubQ 分别测试了纯文字和图文输入。新增的 27 份[示例工作流](workflow)均通过 ComfyUI 导入、连线、提交前校验和重载检查。[下载工作流和 5 个示例素材](https://github.com/T8mars/Comfyui-zhenzhen/releases/download/v2.6.23/Dec24-Models-Workflows.zip)。

### 20261221（v2.6.22）

- 在原 **Seedance 2.6 特价版** 节点的 `model` 下拉框中新增 `seedance-2.6-flash-lowprice`，普通和并发节点都可选。Flash 最多参考 10 张图片、5 段视频和 5 段音频，支持 4–30 秒、720p / 1080p。旧工作流仍默认使用原模型，参考上限保持 30 图、10 视频、10 音频。
- 新增 **Lyria 4 音乐生成**（`zhenzhen/lyria-4`）。可直接输入文字，也可连接一段本地器乐音频或填写公开 HTTPS 音频链接。支持预览，原始 MP3 自动保存，路径由 `local_path` 输出。
- 实测：Flash 文生视频返回 4 秒、1280×720 的带音轨视频；Lyria 4 本地器乐参考返回约 45 秒的 48 kHz 立体声 MP3。上一版待确认的原特价版文生和参考图任务也已完成，均已下载并解码。
- 新增 6 份[示例工作流](workflow)，包括 Flash 文生、参考图、混合参考、并发，以及 Lyria 4 文字和器乐参考。6 份新工作流和 3 份原版工作流均已通过 ComfyUI 画布检查，769 份旧工作流未改动。[下载工作流和 3 个示例素材](https://github.com/T8mars/Comfyui-zhenzhen/releases/download/v2.6.22/Dec21-Models-Workflows.zip)。

### 20261220（v2.6.21）

- 新增平价小屋 **MOSS Portrait** 人像文生图和 **Wonder 3.5** 单图放大节点。两个节点均保存原始 PNG；Wonder 可选 2K 或 4K，接受本地 RGB 图像或公开 HTTPS 图片链接。
- 新增独立的 **Seedance 2.6 特价版**（`seedance-2.6-lowprice`），支持 720p / 1080p、4–30 秒。可使用最多 30 张参考图、10 段视频和 10 段音频；图片用于参考，不作为首尾帧。原版 Seedance 2.6 节点保留。
- 以上 3 个新节点均支持并发提交。原有 LLM 节点的 `model_preset` 新增 `zhenzhen/gm-helium`，该预设的 `max_tokens` 上限为 65,536，其余平价小屋预设维持 32,768。
- 新增 8 份[示例工作流](workflow)，均已清空 API Key 并通过 ComfyUI 导入检查。原有 761 份工作流不变。[下载工作流和 4 个示例素材](https://github.com/T8mars/Comfyui-zhenzhen/releases/download/v2.6.21/Dec20-Models-Workflows.zip)。
- 实测情况：MOSS 人像、Wonder 2K、GM Helium 文本和看图均已返回结果。Wonder 4K 仅做了参数校验。截至 12 月 20 日 05:33（北京时间），Seedance 特价版文生和参考图任务均已受理，进度均为 50%，尚未验证成片。

### 20261219（v2.6.20）

- 新增平价小屋 **Seedance 2.6**：一个节点包含 Flash、Standard、Global Standard 的文生、首尾帧和多模态共 9 个型号。全部以 720p、请求 4 秒实测返回带音轨视频。另增 **MAGI 2 按次版**，参考图模式实测返回 1080p、4 秒带音轨视频。
- 新增 **StepAudio 3 TTS** 和 **ASR Max** 语音转写节点。实测合成 24 kHz 单声道音频再转写，结果与原句一致。
- 新增独立 **Gemini Decision Latest**（`zhenzhen/gm-decision-latest`）节点，通过 `/v1/decisions` 返回结构化选择及概率，不使用聊天接口。
- 新增 16 份空密钥的[示例工作流](workflow)，全部通过 ComfyUI 导入校验，745 份旧工作流不变。Release 的工作流包包含 3 个示例素材。
- 已知限制：测试期间本地 PNG/JPEG 上传接口返回 HTTP 502；参考图模式在改用公开 HTTPS 直链后全部通过。若出现同类错误，可使用节点的 `image_urls` 输入。

### 20261218（v2.6.19）

- 新增平价小屋 **Muse Image 2**（文生图、参考图编辑）和 **Muse Video 2**（文生、首帧、参考图）。图像实测返回 1K WebP；视频三种模式均实测返回 4 秒 720p 带音轨 MP4。两个节点均在 ComfyUI 中验证了 10 个参考图接口的逐个连接与保存重载。
- 新增 **火山字幕擦除**（`volc-subtitle-erase`），提供标准、高精度两种模式。两种模式均实测输出带音轨视频；在本次自制样片上，标准模式效果更干净，高精度模式有残影。
- 平价小屋 **Suno** 保留 `v6.1-wild`，新增 `suno-download`。使用已有 Wild 任务实测下载并解码 MP3、M4A、WAV，未重新生成。
- 新增 9 份空密钥的[示例工作流](workflow)，736 份旧工作流保持不变。Release 中的工作流包还包含原有 Wild 示例和两份测试素材。更新后请重启 ComfyUI 并刷新页面。

### 20261216（v2.6.18）

- 现有 **Suno** 节点的生成操作新增 `v6.1` 和 `v6.1-wild`，保留旧版本和默认值。两种请求均实测返回并解码 2 条音轨。
- 新增 **PixVerse V7**（文生、首帧、图／视频／音频混合参考）和 **Ideogram 4.6**（文生图和参考图编辑）。已实测 3 种视频模式及 2 种图像模式。
- 新增 **Kling 4.5 Preview** 和 **样片转正片**。已实测文生、首尾帧图生、480p 样片转 1080p 档。上游拒绝单独尾帧，因此图生须连接首帧，尾帧可选。
- 新增 **妙手视频镜头切分**：按原顺序下载并输出全部无声 MP4 片段，三镜头自制素材实测返回 3 段。
- 附 12 份不含密钥的[示例工作流](workflow)和 5 份自制素材。724 份旧工作流未改动，更新后请重启 ComfyUI 并刷新页面。

### 20261211（v2.6.17）

- 新增独立的 **Seedance 2.0 满血折扣版**和 **Seedance 2.5 满血折扣版**，每代含文生、首尾帧图生和多模态参考三个模型。六个模型在 480p、4 秒档均通过真实 API 测试，返回可解码且带音轨的 MP4。720p 和满载参考素材未做生成实测。
- 新增独立的 **Nano Banana 3 图层拆分低价版**（`zhenzhen-image-nb-3-layer-decomposition-lowprice`），支持 3–6 层。实测保存了三张 1024×1024 原始 PNG：一张不透明背景、两张透明前景。
- 新增 9 份空密钥的[示例工作流](workflow)（7 份普通、2 份并发）及 5 份自制素材。715 份旧工作流未改动，更新后请重启 ComfyUI 并刷新页面。

### 20261210（v2.6.16）

- 新增 **LTX 视频去字幕／水印**（`ltx-subtitle-watermark-remove`）：接收一段 5–20 秒视频。自制素材实测去除了字幕与角标，部分背景会被重绘。
- 新增 **FLUX 3.1 Video**（`flux-3.1-video`）：一个节点支持文生、首帧图生和图／视频／音频混合参考，合计最多 8 个参考素材，始终带音轨。三个模式均通过 720p 档真实 API 测试；更高档位和 8 素材满载未做付费实测。
- 两个节点都有普通版和并发版。附 6 份空密钥的[示例工作流](workflow)及 4 份自制素材。已有工作流未改动，更新后请重启 ComfyUI 并刷新页面。

### 20261210（v2.6.15）

- 新增 **MiniMax H3 极速换角 Token**（`minimax-h3-comfyui-charswap-fast-token`）：单人物参考图 + 单源视频，不传提示词。5 秒档实测返回 2176×1216、124 帧、含音轨的 MP4；附普通及并发示例。
- 新增 **Nano Banana 3 图层拆分**（`zhenzhen-image-nb-3-layer-decomposition`）：支持 3–6 层，自动按从下到上的顺序保存全部原始 PNG。实测 1K 的一张背景和两张透明前景均已下载并解码。
- 新增独立 **Nano Banana 3 低价版**（`zhenzhen-image-nb-3-lowprice`）：1K 文生图和双参考图编辑已实测。普通和并发节点的 14 个参考图接口均已验证逐个展开、连线和保存重载。2K／4K／8K 和 14 图同时提交未做 API 实测。
- 附 6 份空密钥的[示例工作流](workflow)及 5 份素材。旧节点和旧工作流不变。更新后请重启 ComfyUI 并刷新页面。

### 20261209（v2.6.14）

- 贞贞的 AI 工坊新增独立 **Nano-Banana-3** 节点，固定使用 ai.t8star.org，与平价小屋版独立。支持 1K、2K、4K、8K 文生图和参考图编辑。
- 四个型号均通过真实 API 文生图测试，实测原图为 1024²、2048²、4096²、8192²。双参考图编辑已实测 1K 和 2K；4K／8K 编辑未做付费实测。前端已验证 14 个参考图接口可逐个展开，保存重载不会丢线。
- 附 6 份空密钥[示例工作流](workflow)和 2 张参考图。旧工作流和平价小屋节点保持不变。更新后请重启 ComfyUI 并刷新页面。

### 20261209（v2.6.13）

- 平价小屋新增独立 **Nano Banana 3** 节点（`zhenzhen-image-nb-3`），支持文生图和多参考图编辑、1K／2K／4K 及 14 种画面比例。普通和并发节点均可逐个展开至 14 个参考图接口。
- 1K 文生图与双参考图编辑均通过真实 API 测试。14 个参考图接口的连线及保存重载已经在 ComfyUI 验证；2K、4K 和 14 图同时生成未做 API 实测。旧版 NB 节点与工作流不变。
- 附 2 份空密钥[示例工作流](workflow)和两张参考图片。升级后请重启 ComfyUI 并刷新页面。

### 20261209（v2.6.12）

- 平价小屋新增独立 **Tripo H v3.5** 节点，包含文生 3D、单图生 3D、多视图生 3D。多视图支持 2–4 张图，按正、左、后、右顺序连接。
- 3 个模型均通过真实 API 测试并返回可解码 GLB；ComfyUI 原生 3D 预览和 GLB 保存已验证。原有 Tripo 模型与工作流不变。
- 附 3 份空密钥[示例工作流](workflow)及正面、左侧两张示例图片。升级后请重启 ComfyUI 并刷新页面。

### 20261209（v2.6.11）

- 平价小屋新增独立 **HappyWan 视频节点**（`T8Zhenzhen_HappyWan_LowPrice`），覆盖国内与海外的 Standard／Prime 共 12 个型号，支持文生、首尾帧图生和参考生视频。
- 参考生支持最多 50 张参考图、10 段视频及 10 段音频，素材接口逐个展开。视频编辑、Prime 续写及自动时长按文档接入并通过离线验证。
- 12 个型号均经真实 API 生成可解码 MP4。新增 12 份空密钥[示例工作流](workflow)，每个型号一份。已有 680 份工作流未改动。更新后请重启 ComfyUI 并刷新页面。

### 20261207（v2.6.10）

- 平价小屋新增 **RelayVSR 视频超分 ×2**（`comfyui-relayvsr-x2`）。公网 MP4 直链实测 `960×540 → 1920×1080`，输出带音轨的 10 位 HEVC MP4。上游目前可能拒绝读取本地上传后返回的素材链接；遇到此错误，请断开 `video1`，在 `video_url` 填入可直接下载的公网 HTTPS MP4/MOV 链接。
- 平价小屋新增 **BEN3 极速抠图**（`comfyui-ben3-background-removal`）。单图输入，不需要提示词；实测保存了与原图同尺寸的透明 PNG，并提供遮罩输出。
- 空密钥示例：[RelayVSR ×2](workflow/comfyui-relayvsr-x2.json) · [BEN3](workflow/comfyui-ben3-background-removal.json)。旧工作流不变；升级后请重启 ComfyUI 并刷新页面。

### 20261206（v2.6.9）

- 贞贞的平价 AI 小屋新增 8 个节点：RMBG3 去背景（保存带透明通道的 PNG）、FlashVSR Plus 视频超分 2K、Kandinsky ImageSR 2 图像超分、Vivix W1.2（4 个型号）、PixVerse V6 Max（4 个型号）、FLUX 3.1 图像生成／编辑、Recraft V2 文生图和 MAI Transcribe 2.5 音频转录。
- 现有 LLM 节点新增 `qwen/qwen4-35b-a3b`、`minimax/minimax-m4`，保留并复测 `zhenzhen/muse-spark-open`。
- 17 个模型实测通过 15 个。FLUX 3.1 和 Recraft V2 提交成功，但上游返回图像供应商暂不可用，出图未验收；这两项仍提供空密钥示例。
- 本次新增 17 份[示例工作流](workflow)，发布附件包含这 17 份与原有的 Muse Spark Open 示例，共 18 份。旧工作流不变。更新后请重启 ComfyUI 并刷新页面。

### 20261203（v2.6.8）

- 平价小屋 Midjourney 新增 **Niji 8**。只开启 `niji`、不指定版本时默认使用 Niji 8；仍可从下拉菜单或提示词显式选择版本，不会覆盖用户指定的旧版。
- 修复旧 Midjourney 工作流加载时缺少种子控制项导致的控件错位，不改写旧工作流。默认文生图和显式 Niji 8 编辑均已实测，结果回显 `--niji 8`。
- 空密钥示例：[仅开 Niji](workflow/midjourney-niji8-default-lowprice.json) · [提示词指定](workflow/midjourney-niji8-prompt-lowprice.json) · [图片编辑](workflow/midjourney-niji8-edit-lowprice.json)。更新后重启 ComfyUI 并刷新页面。

### 20261202（v2.6.7）

- 平价小屋新增 **混元 3D v3.6** 文生／图生节点（`hunyuan3d-v3.6-text-to-3d`、`hunyuan3d-v3.6-image-to-3d`），支持多视图、可选纹理和原生 GLB 预览／保存。示例：[文生](workflow/hunyuan3d-v3.6-text-to-3d-lowprice.json) · [图生](workflow/hunyuan3d-v3.6-image-to-3d-lowprice.json)。
- 新增 **Seed Audio 1.5** 音频生成／视频配音、音频分轨、视频翻译配音三个节点，覆盖 Dola 和豆包对应的五个模型；分轨按列表输出独立音轨，翻译配音输出视频和音轨。示例：[分轨](workflow/dola-seed-audio-1.5-separation-lowprice.json) · [视频翻译配音](workflow/dola-seed-audio-1.5-video-dubbing-lowprice.json)。
- 新增 **Anima Base** 独立文生图节点和并发入口，附 [示例工作流](workflow/anima-base-t2i-lowprice.json)；原 LLM 节点追加 `zhenzhen/muse-spark-open`、`minimax/minimax-m3`、`minimax/minimax-m3.1-flash` 三个预设，保留旧参数和默认行为。
- 以上 11 个模型均已真实调用并验证结果，随附 11 份空 API Key 工作流。更新后重启 ComfyUI 并刷新页面。

### 20261129（v2.6.6）

- 平价小屋原 Moss Image 节点新增 `moss-image-jc`：仅文生图，支持 1K／2K／4K，普通和并发版共实测三档。原工作流仍默认使用 `moss-image`，保留旧控件顺序和既有连线。示例：[1K](workflow/moss-image-jc-1k-lowprice.json) · [2K 并发](workflow/moss-image-jc-2k-concurrent-lowprice.json) · [4K](workflow/moss-image-jc-4k-lowprice.json)。
- 平价小屋新增 3 个独立 MiniMax H3 视频节点及并发入口：`minimax-h3-comfyui-turbo-1mp`、`minimax-h3-comfyui-ref-768p`、`minimax-h3-comfyui-wuxia-1440p`。三个模型均已实测生成带音轨 MP4，参考图上限分别为 6／9／9 张，武戏至少需要一张参考图。随附 6 份示例，文件名以 `zhenzhen-minimax-h3-comfyui-` 开头，见 [工作流目录](workflow)。

### 20261128（v2.6.5）

- 平价小屋新增独立 Seed TTS 3.0 语音合成节点（`bytedance-seed/seed-tts-3-0`），内置 502 个音色，支持表达指令和语速。实测合成并解码 24 kHz 单声道 WAV，附 [空密钥示例工作流](workflow/zhenzhen-seed-tts-30-lowprice.json)。

### 20261127（v2.6.4）

- 平价小屋新增独立 Anima v1 文生图节点（`Anima-v1-t2i`）及并发入口，附 2 份空密钥工作流。实际提交已返回可解码的 1920×1088 PNG。
- 平价小屋 GK V1.5 编辑支持 1–5 张参考图；MiniMax H3 角色替换（普通和 Token）最多 3 张。示例见 `workflow/` 下的 `5refs` 和 `3refs` 工作流。H3 旧工作流的既有连线保留，超过上限时需断开多余参考图。

### 20261125（v2.6.3）

- 平价小屋新增独立 Magi 2 视频节点，支持国内 `magi-2`、海外 `magi-2-global`，提供文生、首尾帧、混合参考及并发工作流。详见 [Magi 2 节点说明](docs/magi2-lowprice.md)。

### 20261122（v2.6.2）

- 平价小屋新增 Kling 4 长图、Gemini 2.5 Pro／Flash TTS、MiniMax H3 四款 Token 节点、HeyGen Avatar 6／Turbo 和 Miora 3D；原 LLM 节点增加四个预设，原用法不变。
- 随附 26 份空密钥示例，涵盖电商长图／网页、素材生视频、口播、3D 预览与保存，以及适用的并发入口。详见 [节点与工作流说明](docs/nov21-lowprice.md)。

### 20261119（v2.6.1）

- 新增平价小屋独立节点：Kling 4 图片／组图、MAI Image 2.7／Flash 生成与编辑、Qwen Audio 3.1 TTS。Kling 返回的图片逐张输出，MAI 提供并发版，Qwen 的音色与参考音频入口按模型切换。
- 原 Zhenzhen LLM API 追加 G6.2 Astra／Sol 小屋预设，保留手填模型和原工作流默认行为。本次 8 个模型共 9 次实际请求验证通过，附 15 份空密钥示例。详见 [模型与工作流说明](docs/nov19-lowprice.md)。

### 20261117（v2.6.0）

- 原Seedance 2.5节点追加国内／海外Flash的t2v、i2v、multi六个模型；按模型切换分辨率、样片开关和素材数量，保留Standard原有控件顺序与30图／10视频／10音频上限。
- 新增四个独立小屋节点：MiniMax H3角色替换、武戏、WF漫剧10020、SelfLift10021，同时提供配套并发入口；角色替换支持秒数／帧数两种时长方式。
- 新增豆包Seed TTS 2.0小屋节点，内置473个2.0音色，可搜索并按语种、性别和用途筛选，也可填写自己的复刻音色ID。所有新增生成节点均有小屋APIKEY获取按钮。
- 已保存26份空密钥工作流；六个Flash模型、四个MiniMax模型及中英文TTS共12次实际调用完成提交、轮询、下载和解码。具体参数、搜索名称及验证范围见 [11月17日更新记录](docs/nov17-lowprice.md)。

### 20261116（v2.5.9）

- 修复动态素材接口隐藏后不能恢复的问题：G2.6／GPT Image 2.6 编辑可逐路连接至16张参考图，Seedream／Dola 5.5编辑可连接至10张；同时修复使用同一动态接口助手的其他节点及并发版，不把全部接口常驻作为替代方案。
- 自动清理旧工作流残留的临时隐藏坐标和占位信息，保留真实控件转输入口、插口顺序、既有连线与模型上限。布局不再临时替换真实inputs数组；加载旧工作流即可恢复，不需要删除节点重建。修改后请刷新浏览器页面。
- 修复范围不只两个图片节点：共享助手涉及NB、Qwen、MiniMax、海螺、Wan、Seedance、Omni、FLUX、Muse、HY、Krea、Kling、Vidu、3D及音频相关节点；另外将Suno、Midjourney、V3.1原先独立的隐藏实现纳入同一恢复路径。保持各节点原本支持的素材数量和适用模式，不统一扩大上限。
- 已用实际画布检查原46类节点的270组模式组合，另补查5类入口的114组组合，并对重点节点检查带连线重载、外接提示词与分辨率，以及16／10路真实鼠标连接；未提交API生成任务。“覆盖检查”不等于每一类此前都存在故障，具体复现与验证范围见 [动态接口修复记录](docs/dynamic-inputs-20261116.md)。

### 20261111（v2.5.8）

- 本版包含12个新增独立节点、48份空密钥示例工作流，保留旧节点注册、插口索引及原有控件顺序；没有新增依赖。更新后请重启ComfyUI并刷新页面。
- 新增 **MiniMax H3 ComfyUI Max 视频**、**MiniMax H3 Image 生成/编辑**、**Qwen Image 2.1 Turbo 生成/编辑** 三个独立平价小屋节点及配套并发入口，搜索 `MiniMax H3` 或 `Qwen Image 2.1 Turbo`。底部均有本渠道APIKEY获取按钮。
- 已保存 **8份空密钥工作流**：两个图片模型各含文生/双图编辑，视频含文生/图片/音频/图音混合参考。三款模型本次各一个真实生成任务已完成下载与解码；全部示例通过实际ComfyUI原生保存、外接提示词及固定重跑缓存检查，旧工作流不改写。具体参数与验证范围见 [H3与Turbo说明](docs/h3-turbo-20261111.md)。
- 新增 **Seedream / Dola 5.5 生成/编辑**、**Seedream / Dola 5.5 图像分层**、**Seedance 2.5 草稿转高清** 三个独立节点，渠道均为贞贞的平价小屋，底部有APIKEY获取按钮。搜索 `Seedream` 或 `草稿转高清`。
- 原Seedance 2.5节点末尾追加默认关闭的 `draft`：开启生成480p草稿，再把原 `task_id` 输出连接高清节点；旧模型、插口和原参数顺序保留。5.5分层按实际返回列表保存全部底图/图层，保留透明度、各自尺寸和可选图层元数据。
- 已保存 **11份空密钥示例工作流**：四模型文生/编辑、两模型分层、透明PNG，以及国内/海外草稿转换和完整链路。本次三个代表性真实API任务通过，其他模型使用参考项目已完成结果回放与离线契约验证；详情见 [5.5与草稿转换说明](docs/seedream55-draft-20261111.md)。无新增依赖，重启ComfyUI并刷新页面生效。
- 新增 **Tripo 3D系列（贞贞的平价小屋）**：按3D生成、贴图、重拓扑、网格分割/补全、格式转换、Splat分为六个独立节点，覆盖25个模型，搜索 `Tripo`。使用本插件独立注册名，底部均有平价小屋APIKEY获取按钮。
- 已保存 **29份空密钥工作流**，文件名前缀 `zhenzhen-tripo-`，覆盖全部模型及贴图/分割/补全连线示例，见 [工作流目录](workflow)。结果按完整文件清单保存，GLB可连接原生3D预览与保存节点。
- 按要求仅实测三个任务：P1文生3D、网格分割v1、指定部件quick_cap补全，均成功；其余模型按文档及离线测试验证。34项专项测试及29份实际画布检查通过，旧节点与工作流不变，详情见 [验证与使用说明](docs/tripo-20261111.md)。重启ComfyUI并刷新页面生效。

### 20261109（v2.5.7）

- 新增 **GPT Image 2.6 生成/编辑·6合1（贞贞的AI工坊）** 及并发版，包含 Flare/Sunburst 各基础、2K、4K 模型；搜索 `gpt-image-2.6`。支持静态PNG/JPEG/WebP、蒙版、透明标注及透明结果，不提供GIF，底部保留工坊APIKEY获取按钮。
- 已保存 **16份空密钥工作流**：六模型各文生/双图编辑，以及蒙版、标注、透明保存和并发示例，位于 [工作流目录](workflow)，文件名前缀 `zhenzhen-gpt-image-2.6-`。
- 六模型文生/编辑共12条真实路径已返回并解码图片。工坊大数量参考图仍有上游超限/超时问题，不能称为16张实测通过；编辑请使用默认压缩值。具体渠道差异、测试结果与使用方式见 [验证记录](docs/gpt-image-26-workshop.md)。旧2.5节点及已有工作流不变。
- 更新后请重启ComfyUI并刷新页面。新节点无新增依赖，APIKEY仅使用工作流当前输入，不读取或生成Comflyapi.json。

### 20261108（v2.5.6）

- **Image G 2.6 LowPrice 更新**：`zhenzhen-image-g-v2.6-lowprice` 支持1K/2K/4K、质量档位及PNG/JPEG/WebP，参考图最多16张。按 [最新 API 文档](https://api.seedance.nz/docs/llms.txt)，GIF改为仅文生，保留原文件自动保存与预览。
- **Kling 4 Flash**：在原 `zhenzhen-Kling 4 Omni 全能参考视频（平价小屋）` 节点中选择 `zhenzhen-video-kling-v4-flash`，支持3-20秒、720p、四种比例，以及最多10张图片或5段视频。原Omni仍为默认模型，原主体、音色及混合素材流程不变。
- **Omni 1.2 Flash 独立节点**：新增 `zhenzhen-Video G Omni 1.2 Flash（平价小屋）` 及并发版，对应 `zhenzhen-video-g-omni-1.2-flash-lowprice`，支持3-15秒、360p/720p/1080p/4k，以及最多10张图片或1段视频。新入口均保留平价小屋APIKEY获取按钮。
- **11份新工作流**：G2.6的2K/4K、两种视频模型的文生/双图/本地视频/视频URL，以及双模型并发示例，均已保存到 [工作流目录](workflow)，APIKEY留空。
- **兼容与验证**：旧注册名、插口索引、控件顺序和已有工作流保留。九条真实生成路径、16项专项测试和23份新旧示例画布检查通过；实际尺寸与时长以返回结果为准。无新增依赖，不保存测试密钥，不生成Comflyapi.json。全仓既有测试问题及完整实测结果见 [验证记录](docs/models-20261108.md)。更新后请重启ComfyUI并刷新页面。

### 20261107

zhenzhen-image-g-v2.6-lowprice 从2个参考图改为10个参考图

### 20261106

修复meshy-6-global-text-to-3d  

### 20261105

新增模型及工作流
hitem3d-v2-multi-image-to-3d  
hitem3d-v2-image-to-3d  
hitem3d-portrait-v2.1-multi-image-to-3d  
hitem3d-portrait-v2.1-image-to-3d  
meshy-6-global-text-to-3d  
meshy-6-global-image-to-3d  
zhenzhen-image-g-v2.6-lowprice  
zhenzhen-image-g-v2.6-flare  
zhenzhen-image-g-v2.6-sunburst  
z-image-t2i  
krea-v3-i2i  
krea-v3-t2i  

### 20261101

新增单独节点和模型及工作流  
zhenzhen-image-hy-v3.5-preview  
zhenzhen-video-muse  
zhenzhen-image-muse  
flux-3-image-i2i  
flux-3-image-klein-i2i  
flux-3-image-klein-t2i  
flux-3-image-t2i  
强化下面模型  
zhenzhen/motion-video  

### 20261027-1

新增以下模型及工作流  
kling-v4-custom-element  
kling-v4-custom-voice  
kling-v4-i2v  
kling-v4-omni  
kling-v4-t2v  

### 20261025-1

新增以下模型及工作流,代码动画模型  
zhenzhen/motion-video  
zhenzhen/motion-video-pro  

### 20261023-1

新增以下模型及工作流  
moss-image 

### 202610012-1

新增以下模型及工作流  
zhenzhen-image-nb-pro-lowprice  
zhenzhen-image-nb-2.1-lowprice  
doubao-voice-clone  
doubao-seed-icl-2.0  

### 20261009-1

新增vidu q4配套模型及工作流  
新增nano-banana-2.1配套模型及工作流  
新增flux3配套模型及工作流  
以上均为贞贞的平价AI小屋节点  

### 20261007-1

新增模型及工作流   
gemini-nano-banana-2.1  

### 20261002-1

新增模型及工作流  
dola-seedream-5.0-flash-i2i  
dola-seedream-5.0-flash-layer-decomposition  
dola-seedream-5.0-flash-t2i  
dola-seedream-5.0-flash-i2i  
seedream-v5-flash-layer-decomposition  
seedream-v5-flash-t2i  

### 20260922-1 

新增模型及工作流  
qwen-image-global-2.1  
animate-motion-transfer  

### 20260915-1 

修复gpt image 2.5节点返回卡住的问题

### 20260912-1 

支持双渠道suno v6及配套工作流

### 20260910-1  

优化所有节点，更容易识别贞贞平价AI小屋和贞贞的AI工坊

### 20260909-2  

新增以下模型及工作流  
zhenzhen-image-g-v2.5-lowprice  
zhenzhen-image-g-v2.5-flare  
zhenzhen-image-g-v2.5-sunburst  
渠道：贞贞的平价AI小屋  

### 20260909-1

新增独立节点 zhenzhen-gpt-image-2.5（6合1·AI工坊），支持全部 6 个模型  
贞贞的AI工坊海外版渠道  
gpt-image-2.5-flare  
gpt-image-2.5-flare-2k  
gpt-image-2.5-flare-4k  
gpt-image-2.5-sunburst  
gpt-image-2.5-sunburst-2k  
gpt-image-2.5-sunburst-4k  
新增vosr2图像和视频超分节点  
贞贞的平价AI小屋国内渠道  

### 20260906-1

新增节点支持Minimax H3模型  
配套对应工作流  
贞贞的平价AI小屋渠道  

### 20260904-1

新增节点支持Minimax H3 Max turbo模型  
配套对应工作流  
贞贞的平价AI小屋渠道  

### 20260901-1

新增节点支持Minimax H3 Max模型  
配套对应工作流  
贞贞的平价AI小屋渠道 

### 20260830-1

新增贞贞的平价AI小屋 Omni 1.1 Flash Lowprice 独立视频节点：

- 新增 `zhenzhen-video-g-omni-1.1-flash-lowprice`，按最新 API 文档支持文生、单首帧、1/3 张参考图和参考视频四种模式；原 `zhenzhen-video-g-omni-flash-lowprice` 及旧版兼容节点的 key、控件顺序和模型 ID 均保持不变。
- 支持 4/6/8/10 秒、720p/1080p/4k、16:9/9:16 和 NSFW 检查；参考视频模式提交 `metadata.video_url` 并自动省略 `seconds`。
- 节点带标准 fixed/random seed 缓存控件、国内版 ApiKey 获取按钮和动态素材显隐，并自动接入现有 10 路视频并发提交框架。
- 新增 4 份空 API Key 示例工作流，覆盖文生、首帧、三图参考和参考视频。四种模式均已使用真实 API 完成上传、提交、轮询、下载和 MP4 解码，结果均为 1280×720、24fps、96 帧。
- 完整离线回归 `220/220` 通过；插件探针确认 165 个普通节点、130 个并发提交节点、297 个合并节点和 32 个并发校验代理。

### 20260825-1

Wan 3.0 节点新增 Prime 高速模型并升级为八合一：

- `zhenzhen-wan-3.0-video-lowprice（8合1）` 新增 `wan-3.0-prime-i2v`、`wan-3.0-prime-r2v`、`wan-3.0-global-prime-i2v`、`wan-3.0-global-prime-r2v`，原四模型顺序、默认模型、节点 key 与输入控件顺序保持不变，兼容旧工作流。
- Prime I2V 支持首帧和可选尾帧；Prime R2V 保留文档支持的 10 图、5 视频、5 音频输入。Prime 海外模型不提交 `enable_thinking`，前端也只为两个标准版 Global 模型显示该控件。
- 新增 4 份 Prime 空 API Key 工作流。实测四个 Prime 模型均在 2 秒、480P 下完成生成并下载为可解码 MP4：I2V 为 842×474、30fps、60 帧，R2V 为 832×480、30fps、60 帧。
- 结果下载新增 Tencent COS 官方新域名回退，仅匹配 `*.cos.*.myqcloud.com`，完整保留签名路径和查询参数且不关闭证书校验；Global Prime 的 TLS 下载问题已通过该路径实测恢复。
- 完整离线回归 `219/219` 通过；插件探针确认 164 个普通节点、129 个并发提交节点、295 个合并节点，15 份前端脚本和 8 份 WAN 3.0 工作流校验通过。

### 20260824-1

新增贞贞的平价AI小屋 Wan 3.0 四合一视频节点：

- 新增 `zhenzhen-wan-3.0-video-lowprice（4合1）`，统一支持 `wan-3.0-i2v`、`wan-3.0-r2v`、`wan-3.0-global-i2v`、`wan-3.0-global-r2v`。
- I2V 支持必填首帧和可选尾帧；R2V 支持最多 10 图、5 视频、5 音频，以及互斥的文件 URL / 网页 URL 参考。海外模型额外支持思考模式。
- 支持 `auto` 或 2～30 秒、480P/720P/1080P、6 种文档画幅、生成音频及原生随机种子；模型切换时只显示有效控件，并同步适配 10 路视频并发提交节点。
- 新增 4 份逐模型、空 API Key 示例工作流。完整离线回归 `215/215` 通过；插件探针确认 164 个普通节点、129 个并发提交节点、295 个合并节点。
- 四模型均完成真实上传、提交和轮询。国内 I2V/R2V 已下载并解码有效 MP4；两个 Global 任务当时返回的香港 COS 旧域名在本机 TLS 握手阶段断开。该线路问题已在 `20260825-1` 通过腾讯 COS 官方新域名回退解决。
- 视频流式下载发生连接/TLS 中断后会自动切换无环境代理路由；最终错误只显示错误类型，不再泄露完整结果地址。

### 20260822-1

新增贞贞的平价AI小屋 Omni、混元 3D 与 GK V2 区域编辑工具节点：

- 新增真正调用 `zhenzhen-video-g-omni-flash-lowprice` 的统一视频节点，支持文生、单首帧、1/3 张参考图和参考视频四种模式；旧的 `zhenzhen-video-g-omni-flash` 节点 key 与输入输出保持不变，并标记为旧版兼容，已有工作流无需重连。
- 新增混元 3D v3.1 二合一节点，支持 `hunyuan3d-v3.1-text-to-3d` 与 `hunyuan3d-v3.1-image-to-3d`，图生 3D 可按正、左、右、后、上、下、左前、右前顺序输入最多 8 张视图。
- 3D 首输出使用 ComfyUI 原生 `FILE_3D_GLB`，可直接连接内置 `Preview3D` 与 `SaveGLB`；下载后会校验 GLB 文件头、版本和完整长度，并在多个附件中优先选择实际 GLB。
- 新增 `zhenzhen-image-gk-v2-segment` 与 `zhenzhen-image-gk-v2-region-edit` 两个工具节点。分割节点输出 `image_id`、对象 JSON 和完整结果；区域编辑支持对象索引、矩形框和归一化选区三种选择方式，并严格保持三者互斥。
- 新增 8 份空 API Key 示例工作流，覆盖 Omni 四种模式、文生/图生 3D、智能分割，以及“生成图片 → 分割 → 区域编辑 → 保存图片”的完整串联流程。
- 真实验证完成 GK V2 生成、分割、区域编辑，Omni 文生、首帧和三图参考，以及混元文生/图生 3D；两种 3D 结果均实际通过 ComfyUI 原生预览和 GLB 保存。Omni 参考视频按最新文档及参考项目协议提交，两次均由上游在任务末端返回失败，节点保留正确协议并透传明确错误。
- 完整离线回归通过 `199/199`；插件探针确认 163 个普通节点、128 个并发提交节点、293 个合并节点，14 份前端脚本及本次 8 份工作流通过语法、JSON 与敏感信息检查。

### 20260821-1

新增贞贞的平价AI小屋 GK V2 图像编辑与 FlowMusic 节点：

- 新增独立节点 `zhenzhen-image-gk-v2-edit-lowprice`，精确调用 `zhenzhen-image-gk-v2-edit`；支持 1～3 张有序参考图、`auto` 与 13 种固定画幅、`1k / 2k`、一次生成 1～10 张图片及可选 NSFW 检查，不改变原 `zhenzhen-image-gk-v2-lowprice` 文生图节点。
- 新增 `zhenzhen-flowmusic-lowprice（9合1）`，统一支持音乐生成、歌词生成、上传音频、续写、片段替换、整曲改编、人声/伴奏分离、音频导出和音乐视频；切换操作时只显示当前接口有效的输入。
- FlowMusic 输出 ComfyUI AUDIO/VIDEO、文本、`clip_id`、主结果 URL/路径、全部结果 URL/路径、任务 ID 和完整响应；多结果保持接口顺序，Stems ZIP 不会被误当成音频解码。
- 新增 10 份空 API Key 示例工作流。FlowMusic 工作流覆盖全部 9 项操作，并示范使用上游节点输出的 `clip_id` 串联续写、替换、Cover、分轨和导出。
- 真实验证已完成：GK V2 Edit 上传本地图并返回 `1024×1024 RGB`；FlowMusic 9 项操作均完成提交、轮询和对应文本/音频/ZIP/MP4 下载校验，片段替换按文档使用 `lyria-3.5`。
- 完整离线回归通过 `184/184`；插件探针确认 159 个普通节点、126 个并发提交节点、287 个合并节点，GK V2 Edit 自动接入图片并发，FlowMusic 保持多媒体串行输出契约。

### 20260818-1

新增贞贞的平价AI小屋视频超分节点并更新 Seedance 2.5：

- 新增 `zhenzhen-FlashVSR-video-upscale-lowprice`，精确调用 `FlashVSR_video_upscale`；只接受一个 480P、3～15 秒的本地视频或公网视频 URL，不发送提示词、时长、分辨率等无关参数。
- 节点复用国内版 Settings、素材上传、兼容视频任务轮询和稳健下载链路，并自动生成现有 10 路视频并发提交节点。
- Seedance 2.5 全部 6 个模型的 `resolution` 新增文档枚举 `native1080p`；原分辨率选项、默认值和旧工作流保持不变。
- 新增空 API Key 的 FlashVSR 示例工作流和 opt-in 真实测试脚本；测试密钥、任务号、结果 URL 和测试媒体不会写入仓库。
- FlashVSR 视频超分链路此前已通过真实节点全链路验证：854×480、3 秒 H.264 本地输入完成上传、提交、轮询和下载，输出为 1920×1024 H.264 MP4；完整离线回归通过 170 项测试，插件注册 157 个普通节点和 125 个并发提交节点。

### 20260814-1

更新贞贞的平价AI小屋 `zhenzhen-minimax-h3-ow-fast-video-lowprice` 节点：

- Fast 节点由二合一扩展为五合一，新增 `minimax-h3-ow-t2v-fast`、`minimax-h3-ow-fl2va-audio-drive-fast`、`minimax-h3-ow-ref2va-audio-drive-fast`。
- T2V Fast 仅使用必填提示词；两种 Audio Drive Fast 必须连接一张 `image1` 和一段 `audio`，本地音频转为 WAV 上传并按文档发送到 `metadata.audio_urls`。
- 原 I2V Fast 单首帧与 R2V Fast 最多 9 张参考图的行为保持不变；旧工作流的图片插槽与 `api_config` 连线索引不变。
- 前端会按模型显示 0、1 或 9 个图片输入，并只在两种音频驱动模型下显示音频输入；普通节点和 10 路视频并发提交节点同步支持。
- 新增 3 份逐模型示例工作流，API Key 和运行结果保持空白。三个新模型均以 5 秒、480p 完成真实上传、提交、轮询、下载与 MP4 解码验证。
- 完整离线回归通过 163 项测试；插件成功注册 156 个原节点和 124 个并发提交节点，全部前端脚本及三份新增工作流通过语法和敏感信息检查。

### 20260812-2

新增贞贞的平价AI小屋图片与音频节点：

- 独立节点 `zhenzhen-image-gk-v2-lowprice`；三合一 `zhenzhen-wan-2.7-global-image-lowprice`；二合一 `zhenzhen-qwen3-tts-lowprice`；四合一 `zhenzhen-minimax-audio-lowprice`；二合一 `zhenzhen-mureka-bgm-lowprice`。
- Wan 支持文生图和 1～9 张本地图像编辑；Qwen、MiniMax、Mureka 按模型动态显示有效参数，Mureka 会按接口顺序下载全部音频结果。
- 图片节点接入现有 30 路图片并发提交框架，音频与多结果列表节点保持串行输出契约；新增 12 份逐模型、空 API Key 的示例工作流。
- 12 个精确模型均通过真实上传、提交、轮询、下载和 ComfyUI 解码验证。MiniMax/Mureka 的 MP3 在 `torchaudio` 无后端时会自动使用一键包内置 FFmpeg 解码，无需新增依赖。
- 完整离线回归通过 159 项测试；整包成功注册 156 个原节点和 124 个并发提交节点，14 份本次相关工作流通过 JSON 与敏感信息审计。

### 20260812-1

更新贞贞的平价AI小屋图层拆分节点：`zhenzhen-seedream-v5-pro-layer-decomposition-lowprice`。

- 原节点新增海外模型 `dola-seedream-5.0-pro-layer-decomposition`，与国内 `seedream-v5-pro-layer-decomposition` 共用同一节点；国内模型继续作为默认值，旧工作流无需重连。
- 模型选项追加在原有控件和执行 seed 之后，兼容更新前保存的 `widgets_values`；执行 seed 只控制 ComfyUI 缓存，不会发送给图层拆分 API。
- 两个模型都完整读取有序 `image_urls`，按相同索引输出 IMAGE/MASK 列表，不排序、不去重、不截断，也不强制统一不同图层的尺寸。
- 新增 Dola 示例工作流，并更新国内示例工作流；两者均通过 `Join Image with Alpha` 恢复透明通道并由 `Save Image` 保存全部结果，API Key 保持空白。
- Dola 真实接口验证成功：一次返回 5 张图片，包括 1 张 1024×1024 底图和 4 张不同尺寸图层，全部 5 组 IMAGE/MASK 均成功下载并匹配。
- 完整离线回归通过 159 项测试；整包成功注册 156 个原节点和 124 个并发提交节点，图层列表节点未被错误包装为单图并发节点。

### 20260811-1

新增贞贞的平价AI小屋三合一提示词增强节点：`zhenzhen-minmax-h3-context-ir-lowprice`。

- 精确支持 `minmax-h3-context-ir-text`、`minmax-h3-context-ir-image`、`minmax-h3-context-ir-multimodal`，保留上游模型名中的 `minmax` 拼写。
- Text 使用文本和固定画幅；Image 支持 1-2 张首尾帧；Multimodal 支持最多 9 图、3 视频、3 音频，画幅可选 `adaptive` 或交由 API 默认处理。
- 节点输出增强后的 `result_text`、任务 ID 和完整响应，不下载视频；切换模型时自动显示对应素材入口。
- 带 ComfyUI `fixed / randomize / increment / decrement` 执行 seed。seed 只控制缓存，不发送给 API；`fixed` 且输入不变时不会重复创建付费任务。
- 新增文本、图像、多模态 3 份工作流，均使用国内版 Settings 且 API Key 留空。真实接口已逐个验证，三种模式均返回非空增强提示词，多模态实测覆盖图片、H.264 MP4 和 WAV。

### 20260810-2

统一提高生成结果媒体的最低下载超时：

- 图片、视频、音频及其他生成结果的单次连接/读取超时最低为 `120s`，覆盖普通节点和并发节点共用的下载路径。
- 旧值低于 `120s` 时自动抬到 `120s`；原本为 `120/180/300/600/1200s` 的配置保持不变，不缩短已有长超时。
- 结果 CDN 因失效的 `HTTP_PROXY` / `HTTPS_PROXY` 环境变量发生 `ConnectionError` 时，会自动用不读取环境代理的独立 Session 直连；正常代理、HTTP 业务错误和媒体解码错误不切换。
- 只调整生成结果下载，不改变 API 提交、任务轮询、素材上传或 FFmpeg 处理的超时。

### 20260810-1

贞贞的AI工坊（海外版）新增 `.org / .cn` 自动容灾：

- 旧工作流和 API Settings 继续默认使用 `https://ai.t8star.org`，无需增加控件或重新连接节点。
- 首次请求会检查海外 API 的 DNS、TCP 与 TLS 可达性；`.org` 无法建立连接时自动改用 `https://ai.t8star.cn`，成功结果缓存 10 分钟后重新优先检查 `.org`。
- TLS 握手、DNS 或连接阶段失败可安全切换一次；轮询 GET 可切换一次。HTTP 参数错误、鉴权失败、余额不足、服务端业务错误及提交后的读取超时均不会跨域重发，避免重复创建付费任务。
- 切换仅作用于贞贞海外版两个官方域名，不影响贞贞的平价AI小屋、FAL 官方域名、自定义 IP 或结果 CDN；不新增第三方依赖。

### 20260809-3

补齐生成节点的 ComfyUI 随机种子与缓存控制：

- 对当前没有原生 `seed` 的 52 个图片、视频、音频和 3D 生成节点，在原控件末尾追加执行 seed，并支持 `fixed / increment / decrement / randomize`。
- `fixed` 且其他输入不变时复用 ComfyUI 缓存，不会再次提交 API；切换为 `randomize` 或修改 seed 后才发起新请求。
- 兼容 seed 只参与 ComfyUI 执行与缓存，不会发送给本来不支持 seed 的上游 API；已有原生 seed 的节点保持原定义。
- API Settings、素材上传、Upscaler、背景移除、文本样式等非生成节点不增加 seed；并发发射节点同样支持 fixed 缓存，不会重复提交已完成任务。
- 新字段位于所有旧控件之后，旧工作流缺少该尾部字段时使用默认值，不改变已有 `widgets_values` 的位置。

### 20260809-2

新增贞贞的平价AI小屋独立节点：`zhenzhen-minimax-h3-ow-fast-video-lowprice`。

- 一个节点包含 `minimax-h3-ow-i2v-fast` 与 `minimax-h3-ow-r2v-fast`；支持 5/10/15 秒、480p/720p 和文档列出的 8 种画幅。
- I2V Fast 只显示并使用 `image1`；R2V Fast 显示 9 个参考图入口，并按已连接槽位顺序提交。
- 节点自动获得 10 路视频并发提交版本，切换模型时原节点和并发节点会同步调整图片入口。
- Hailuo H3 的 `hailuo-h3-t2v`、`hailuo-h3-i2v`、`hailuo-h3-multi` 新增并默认使用 `768P`，同时保留 `2K` 兼容旧工作流。
- 新增 2 份 Fast 模型工作流，国内 Hailuo H3 的 3 份工作流更新为 `768P`；示例 API Key 均为空。

### 20260809-1

新增贞贞的平价AI小屋独立节点：`zhenzhen-seedream-v5-pro-layer-decomposition-lowprice`。

- 单图输入，支持可选提示词、`auto / 1k / 1.5k / 2k` 和 PNG/JPEG；透明图层建议使用 PNG。
- 完整读取 API 返回的底图和全部图层，按原顺序输出 `IMAGE` 与 `MASK` 列表，不缩放、不拼批、不截断。
- 配套工作流使用 ComfyUI 原生 `Join Image with Alpha` 与 `Save Image`，会逐项恢复透明通道并保存全部结果，无需额外辅助节点。
- 真实接口验证一次返回 7 张图片：1 张 1024×1024 底图和 6 张不同尺寸透明图层，URL、IMAGE、MASK 与数量输出完全一致。

<img src="https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/6.jpg" width="70%" alt="new node"><br>
如果报错了，请查看上面的代码，不一定都是你的问题，或者服务器问题，尤其SORA2，大部分情况是OPENAI的问题，当你发生500报错了，请在跑一次就可以了！<br>
<img src="https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/oss.png" width="70%" alt="new node"><br>
由于NanoBanana Pro 4K的图像文件过大，在跨境下载时候容易导致失败，新增OSS设置(对象存储服务)<br>
登录网站-令牌-你使用的APIKEY-编辑-拉到底部-选择CN或者US的OSS即可解决问题，如果报错也可以在comfyui终端检查最后报错代码，其中有下载地址，可以下载图片！

### 通知

我们是海外服务器，如果打不开贞贞的AI工坊或者连通不上，报443错误，请求API都需要开启魔法，望周知<br>
部分人完全是因为用的Vpn软件问题，请用常规软件！开Tun模式<br>
开源免费版仓库：https://github.com/2dust/v2rayN/releases<br>
下载Windows版本！<br>
另外360防火墙这些垃圾软件也可能导致这个问题！请关闭！包括有些人的路由器设置！<br>
目前由于谷歌风控严重，nano-banana-pro和gemini-3.1-flash-image-preview模型需要用优质分组比较稳定<br>
由于openai风控严重，暂时可用的分组是sora-vip分组

### 海外版自动充值说明(暂时关闭注册，后续再开放)

目前充值 方案2种

第一种，下载最新的批量本地整合包：https://pan.quark.cn/s/fa2d15404655 或者免费的无限画布：https://pan.quark.cn/s/e8c19b5c9d2b<br>
启动后，右上方就有小额充值<br>
第二种，大额充值以及Discord机器人充值<br>
目前进下面频道机器人会自动私信发您充值方法<br>
手动找机器人和对应教程：<br>
自动充值视频教程：https://www.youtube.com/watch?v=VLxEZ7Yw_74<br>
自动充值图文教程：https://my.feishu.cn/wiki/XWszwNJsZiULhbk2nbqcTczSnNb?from=from_copylink<br>
频道链接：https://discord.gg/sAK2THPWhZ

这是海外频道，内地网络打不开注意，如果没有账号，也没有GMAIL老账号可以，可通过海外账号星球：accboy7t8star.acceboy.com，购买一个老的gmail账号，国内邮箱账号或者新邮箱很容易封号，务必注意！请合规使用，网站目前运营正常，每日都在正常更新。注意ID绑定一定要正确，错误无法退回，无法换冲。

<<<<<<< HEAD
### 20260901-1

新增贞贞的平价AI小屋独立节点：
支持 `hailuo-h3-max-t2v` 文生视频和 `hailuo-h3-max-i2v` 首尾帧图生视频。
支持 5 到 15 秒、480P/768P；文生视频提供固定比例选择，图生视频支持必填首帧和可选尾帧。
新增 2 份对应工作流，APIKEY 和运行结果均不写入工作流。

### 20260831-2

修正节点冲突，重做全部工作流

### 20260830-1

新增模型：zhenzhen-video-g-omni-1.1-flash-lowprice

### 20260824-2

优化下载

### 20260824-1

新增贞贞的平价AI小屋 Wan 3.0 四合一视频节点：`zhenzhen-wan-3.0-video-lowprice（4合1）`。  
支持 `wan-3.0-i2v`、`wan-3.0-r2v`、`wan-3.0-global-i2v`、`wan-3.0-global-r2v`。  
I2V 支持首帧和可选尾帧；R2V 支持最多 10 张图片、5 个视频、5 段音频，以及互斥的文档或网页参考。  
新增 4 份对应工作流，APIKEY 和运行结果均不写入工作流。  

### 20260822-1

新增模型和节点  
zhenzhen-video-g-omni-flash-lowprice  
hunyuan3d-v3.1-image-to-3d  
hunyuan3d-v3.1-text-to-3d  
zhenzhen-image-gk-v2-segment  
zhenzhen-image-gk-v2-region-edit  
配套工作流已更新  

### 20260821-2

优化节点：Zhenzhen_nano_banana2_edit

### 20260821-1

新增模型及对应节点  
zhenzhen-image-gk-v2-edit  
新增音乐模型系列 Lyria 3.5  
flowmusic-video-clip  
flowmusic-upload-audio  
flowmusic-stems  
flowmusic-replace  
flowmusic-lyrics  
flowmusic-generation  
flowmusic-extend  
flowmusic-download-audio  
flowmusic-cover  
配套工作流已更新

### 20260818-1

seedance2.2新增原生1080P选项：native10180p  
新增视频放大模型：FlashVSR_video_upscale  

### 20260814-1

新增模型和节点更新
minimax-h3-ow-ref2va-audio-drive-fast  
minimax-h3-ow-fl2va-audio-drive-fast  
minimax-h3-ow-t2v-fast  
支持音频驱动口型数字人和文生视频低价版  

### 20260812-1

新增图像模型grok-imagine-2(WIP)，目前只支持文生图，功能过于复杂逆天，还没研究明白，后续支持其他功能
应用户要求新增图像模型：wan-2.7-global-i2i，wan-2.7-global-i2i-pro，wan-2.7-global-t2i
新增音频模型：qwen3-tts-flash，qwen3-tts-instruct-flash，minimax-music-2.6，minimax-speech-2.8-hd，minimax-speech-2.8-turbo，minimax-voice-clone，mureka-v8-bgm，mureka-v9-bgm

### 20260811-2

新增宽审核模型，图像分解，最多可分解16层：dola-seedream-5.0-pro-layer-decomposition  
工作流同步更新，贞贞的平价AI小屋渠道  

### 20260811-1

新增节点包含模型：  
minmax-h3-context-ir-image  
minmax-h3-context-ir-multimodal  
minmax-h3-context-ir-text  
配套工作流已更新，官方minimax h3提示词增强节点和API调用  

### 20260810-2

优化所有生成节点下载逻辑  

### 20260810-1

请求自动检查可达性，.org 连接/TLS 失败时切换至 .cn，缓存 10 分钟。优化网络兼容性  

### 20260809-3

应用户要求，补充生成节点随机种子

### 20260809-2

新增支持minimax-h3-ow-i2v-fast,minimax-h3-ow-r2v-fast  
新增支持minimax-h3之前官方节点的768P  
对应工作流  

### 20260809-1

新增seedream-v5-pro-layer-decomposition对应工作流及节点，支持图像分层    
新增flu3视频模型对应工作流及节点    
新增minimax h3 海外版模型工作流及节点   

### 20260808-1

新增seedance2.5配套节点  
新增全套seedance2.5工作流  
贞贞的平价AI小屋调用  

### 2026087-1

新增统一重试下载器 [media_download.py]  
支持临时 503、结果未就绪、无效图片内容等情况。    
修复 [Comfly.py]中 Nano Banana 2 串行、S2A 和并发路径。  
同步加固 Nano Banana、Qwen、Gemini、GPT Image、Seedream、Flux、Jimeng、FAL 等同类图片节点。  
失败信息不再泄露签名图片 URL。  

### 2026086-1

新增qwen image 3相关节点  
新增minimax h3 ow相关节点  

新增模型：  
qwen-image-3.0-global-i2i  
qwen-image-3.0-global-pro-i2i  
qwen-image-3.0-global-pro-t2i  
qwen-image-3.0-global-t2i  
qwen-image-3.0-i2i  
qwen-image-3.0-pro-i2i  
qwen-image-3.0-pro-t2i  
qwen-image-3.0-t2i  
minimax-h3-ow-i2v  
minimax-h3-ow-r2v  
minimax-h3-ow-t2v  

新增对应工作流以及并发工作流，以上模型属于贞贞的平价AI小屋


### 2026085-1

支持图像30并发以及视频10并发  
节点搜索：Concurrent，支持所有图像和视频的并发  
示例工作流在workflow目录下  

=======
>>>>>>> 9f93c1ae1c99828234d996f12d3e86e1ff1db15a
### 20260731-1

新增minimax H3海螺视频的节点及配套工作流

### 20260727-1

新增模型midjourney v 8.2及配套工作流

### 20260726-2

修正 `zhenzhen-image-g-v2-lowprice` 的节点体验：

- 示例节点统一显示为“Image G V2 图像生成/编辑”，准确覆盖文生图与参考图编辑能力。
- `size` 改为常用比例下拉，包含 `1:1`、`16:9`、`9:16`、`21:9`、`9:21`、`4:3`、`3:4`、`3:2`、`2:3`、`4:5`、`5:4`，并保留文档支持的自定义 `WxH`；旧工作流直接保存的 `WxH` 会自动迁移。

### 20260726-1

新增贞贞的平价AI小屋（国内版）统一节点：`zhenzhen-image-nb-lowprice`。

- 一个节点包含 `zhenzhen-image-nb-flash`、`zhenzhen-image-nb-2`、`zhenzhen-image-nb-2-lite`、`zhenzhen-image-nb-pro`。
- 四个模型均支持文生图和最多 14 张参考图的图像编辑，切换模型时自动匹配可用分辨率、比例和生成数量。
- 原 `zhenzhen-video-v31-lowprice` 节点新增 `zhenzhen-video-v31-lite`，仅支持固定 8 秒文生视频；Fast 和 Quality 老工作流保持兼容。
- 新增 9 份对应工作流，工作流不保存 APIKEY、任务号和历史生成结果。
- 已使用真实接口验证四个图像模型的文生图与图像编辑，以及 V3.1 Lite 文生视频，共 9/9 成功。

### 20260725-3

新增贞贞的平价AI小屋（国内版）统一节点：`zhenzhen-midjourney-lowprice`。

- 一个节点覆盖 Midjourney Imagine、Blend、Describe、Edits、Upscale、Variation、High/Low Variation、Reroll、Zoom、Pan、Inpaint、Modal、Video 和两种 Remix 共 16 项操作。
- 切换操作时只显示对应参数，复用现有国内版 API Settings，节点底部提供国内版 ApiKey 获取按钮。
- 支持 4 张图片、四宫格、4 段视频、文本、结果 URL、本地路径、task id、buttons 和完整响应输出。
- 新增 19 份示例工作流，覆盖全部 16 项操作及参考图、任务复用视频、首尾帧视频；工作流不保存 APIKEY 和历史运行结果。
- 已使用真实接口逐项验证 16/16，包含图像、Describe 文本、Inpaint/Modal 局部重绘和 Video。

### 20260725-2

新增贞贞的平价AI小屋（国内版）统一节点：`zhenzhen-suno-music-lowprice`。

- 一个节点覆盖 Suno 音乐生成、歌词、导入、续写、翻唱、参考生成、混音、音效、音色、分轨、导出、分析和编辑等全部 31 项操作。
- 切换操作时自动显示对应参数，复用现有国内版 API Settings，节点底部提供国内版 ApiKey 获取按钮。
- 新增 31 份对应工作流；需要源任务的操作已经连接前置生成或导入节点，工作流不保存 APIKEY 和历史运行结果。
- 已使用真实接口逐项验证 31 个操作；本地上传至少 6 秒，创建音色素材需为 10-240 秒。

### 20260725-1

新增 6 个贞贞的平价AI小屋（国内版）节点：

- `zhenzhen-image-g-v2-lowprice`：支持文生图和最多 16 张参考图的图生图。
- `zhenzhen-video-g-omni-flash-lowprice`：支持文生视频、图生视频、视频编辑和任务续作。
- `zhenzhen-video-gk-v15-lowprice`：支持文生视频和最多 7 张参考图的视频生成。
- `zhenzhen-video-v31-lowprice`：合并 V3.1 Fast 与 Quality 模型。
- `zhenzhen-whisper-1-lowprice`：同步音频转写，支持 JSON、字幕和纯文本格式。
- `zhenzhen-image-gk-v15-lowprice`：合并 GK V1.5 文生图与图像编辑模型。

所有节点复用国内版 API Settings，节点底部提供国内版 ApiKey 获取按钮，并补充各支持模式的示例工作流。示例工作流不保存 APIKEY 或历史运行结果。


### 20260721-1

新增独立稳定版节点：`zhenzhen-image-g2-lowprice`，适用于文生图和图像编辑。

- 支持 `zhenzhen-image-g2-t2i` 文生图和 `zhenzhen-image-g2-i2i` 图像编辑。
- 复用贞贞的平价AI小屋 API Settings，G-2 分辨率固定为 `1k`，可选择画面比例，图像编辑支持 1-10 张参考图。
- 不修改原有 `zhenzhen-sd2-seedream-v5-pro-lowprice` 节点及其 API 请求。
- 新增 G-2 文生图和图像编辑示例工作流，示例不保存 APIKEY 或历史运行结果。
- 已真实验证两个模型均可完成提交、轮询、结果下载，并转换为 ComfyUI `IMAGE` 输出。

### 20260716-1

新增：可灵，海螺，VIDU相关节点  
更新对应工作流（贞贞的平价AI小屋对应API）  

### 20260715-2

新增节点：zhenzhen-upscaler-lowprice  
更新对应工作流（贞贞的平价AI小屋对应API）  

### 20260715-1

新增节点zhenzhen-wan-2.7-spicy-i2v-lowprice，支持宽审核图生视频  
zhenzhen-sd2-seedream-v5-pro-lowprice节点新增宽审核模式，支持文生图和图像编辑，电商出海必备！  
更新对公3个工作流

### 20260714-1

新增happy horse1.1配套工作流  
新增seed audio 1.0配套工作流  

### 20260713-1

去掉之前新增的依赖
新增happ horse 1.1 T2V/I2V/R2V模型（贞贞的平价AI小屋（国内版））  
新增字节最新seed-audio 1.0模型（贞贞的平价AI小屋（国内版））  

### 20260712-2

修复报错

### 20260712-1

贞贞的平价AI小屋（国内版）：https://api.seedance.nz/sign-up?aff=5f4w  
支持新网站的seedance2.0(75折，支持宽审核)  
支持seedream v5 pro(75折)  
新增节点：zhenzhen-sd2-seedream-v5-pro-lowprice  
新增节点：zhenzhen-seedance2-low-price  
新增节点：zhenzhen-seedance2-low-price-api-settings  
新增对应3个工作流  
ZHENZHEN API SETTING节点新增贞贞的平价AI小屋的Baseurl  
所有节点增加对应的APIKEY获取方式  

### 20260710-1

更新模型seedream-v5-pro，新增节点：zhenzhen-seedream-v5-pro  
新增对应的文生图和图像编辑工作流  
即将发布新网站，贞贞的sd2，平价官方渠道包含seedance2/seedance2.5等，是贞贞的AI工坊的国内站，只有国内模型，价格约为目前的7.5-8折，仅保留基本维护费用，非营利性站点，仅方便大家学习使用，预计在2天内上线，我还在做最后完善  

### 20260702-1

更新模型gemini-3.1-flash-lite-image，配套节点也更新了，只能1K，谷歌官方定的

### 20260625-2

香蕉系列模型增加9:21的尺寸

### 20260625-1

谷歌香蕉模型从preview模型升级为正式版

模型名字需要修改，如之前是 gemini-3-pro-image-preview ，需要改为 gemini-3-pro-image，请求的模型名字之前带preview 的都去掉preview

以下是新名字

gemini-3-pro-image  
gemini-3-pro-image-2k  
gemini-3-pro-image-4k

gemini-3.1-flash-image  
gemini-3.1-flash-image-512px  
gemini-3.1-flash-image-2k  
gemini-3.1-flash-image-4k

特殊的nano-banana-pro模型不需要修改

### 20260624-1

新增支持seedance2.0的mini模型，720P价格是满血版的一半左右，按照TOKEN  
新增seedance2.0的原生4K模式，电影级质感，不排队  
对应工作流已更新  

### 20260619-1

gpt-image-2 默认分组恢复2K,4K  
新增image2-4K专属分组0.08积分  

关于大家关心的gpt-image-2的2K，4K我们一直在努力优化，目前可用4K分组包含长期稳定备用的FAL模型，微软的azure特价组，以及今天重新恢复的default分组及新增的image2-4K专属分组  

### 20260618-1

新增4个最新节点及多个新模型  

zhenzhen-sensenova-u1-infographic-fal  
zhenzhen-kling-video-v3-turbo-fal，合并 Kling v3 Turbo standard/pro 的文生视频和图生视频 4 个端点  
zhenzhen-zonos2-fal  
zhenzhen-boogu-image-fal，合并 Boogu 文生图和图片编辑  
对应4个工作流已更新  

### 20260615-1

gpt-image-2-vip模型下架，早上导致整个网站堵塞，目前gpt-image-2拥堵已解决，提示未启动的早上那些不用管，这些不会出来了， 也不会扣费，重新跑，正在处理其他的

### 20260614-1

新增gpt-image-2-vip模型，支持2K,4K，0.1积分，目前稳定，出图极速

### 20260613-1

新增以下最新模型能力节点

zhenzhen-bernini-r-video-fal参考生视频及视频编辑  
zhenzhen-bernini-r-edit-image-fal图像编辑  
zhenzhen-luma-ray-v3.2-fal文生视频及图生视频  
zhenzhen-luma-uni-1-v1-fal文生图及图像编辑
zhenzhen-bria-video-background-removal-v3-fal视频去背景  
zhenzhen-nemotron-asr-multilingual-fal语音转文字  
zhenzhen-bria-genfill-v2-fal图像编辑  
zhenzhen-luma-ray-v3.2-video-to-video-fal视频风格转绘  
zhenzhen-pixelcut-video-background-removal-fal去背景  
更新对应的工作流,FAL模型预扣3.4，生成完后多退少补

### 20260612-1

新增zhenzhen-grok-video-1.5-new模型，默认720P，分组default，3个模型，分别是6S,10S,15S，6S 0.5积分，后面2个0.7积分

zhenzhen-grok-video-1.5-new-6秒-15秒图生视频(0.5-0.7积分).json

### 20260611-1

更新grok-video-3模型支持grok imagine 1.5模型，default分组 10S 0.5积分
工作流同步更新


### 20260610-1

除了Fal节点外的gpt-image-2新增gpt-image-2-2k模型-gpt-image-2-4k模型
这两个模型使用default分组，0.1积分，作为低价备用模型
这两个模型并非之前gpt-image-2的分支模型
新增工作流：zhenzhen-gpt-image-2-4k-备用渠道默认分组0.1积分.json
新增工作流：zhenzhen-gpt-image-2-2k-备用渠道默认分组0.1积分.json

### 20260607-1

新增模型omni_flash-10s（谷歌最新视频模型）
更新zhenzhen-veo-omini节点
1积分10秒

### 20260604-1

新增以下节点和工作流

zhenzhen-sonilo-video-to-music-fal视频配音

zhenzhen-mai-image-2.5-edit-fal图像编辑

zhenzhen-hyper3d-rodin-v2.5-fal-GBL模型3D模型生成

zhenzhen-mai-image-2.5-fal文生图

zhenzhen-cosmos-3-super-fal图生视频

zhenzhen-cosmos-3-super-fal文生图 

zhenzhen-recraft-v4.1-文生图

zhenzhen-flux2-pro-vto专业换装

zhenzhen-ideogram-v4-文生图

zhenzhen-topaz-image-高清放大

zhenzhen-topaz-video-视频放大

zhenzhen-sora2-fal视频生成

zhenzhen-krea-v2-多风格融合

### 20260601-1

更新zhenzhen-grok-vieo-1.5节点以及工作流（用default分组，这是FAL模型）

### 20260530-2

更新zhenzhen-sora2-fal节点

### 20260530-1

grok-video-fal节点新增多参考图生视频模式，原本是图生视频，现在变成可选，增加对应工作流
新增zhenzhen-grok-image节点，支持grok-image-4.2多图编辑
新增zhenzhen-sora2-fal节点，支持文生视频，图生视频（可能有点问题，白天我再看下）

### 20260520-1

升级Comfly_gpt_image_2_official_ratio_stable节点，支持自定义尺寸（单边需要被32整除）
新增工作流：zhenzhen-gpt-image-2-official_ratio_stable-自定义尺寸.json

### 20260519-1

新增Comfly_gpt_image_2_official_ratio_stable节点


### 20260517-2


重写Fal相关模型节点的轮询逻辑，修正之前后端报错，前端还在运行的问题

增加：Comfly_grok_video_fal节点

增加：Comfly_nano_banana_2_fal节点

增加：Comfly_nano_banana_pro_fal节点

增加：Comfly_seedance2_fal节点

增加：zhenzhen-seedream-v5(即梦V5)-fal.json工作流

增加：zhenzhen-grok-video-fal.json工作流

增加：zhenzhen-nanobanana-2-fal.json工作流

增加：zhenzhen-nano-banana-pro-fal.json工作流

增加：zhenzhen-seedance2.0多参-fal.json工作流


### 20260517-1

https://ai.t8star.cn 即将弃用，baseurl改成国际域名https://ai.t8star.org

请务必注意，预计10天内老域名失效，节点已更新


### 20260515-4

Comfly_veo3_1_fal更新，刚才弄错了

### 20260515-3

新增节点：Comfly_veo3_1_fal

工作流：zhenzhen-veo3.1-fast-fal.json

我跑了下大概4个币左右

### 20260515-2

更新gpt-image-2-fal超时问题


### 20260515

新增节点：Zhenzhen GPT Image 2 Fal，支持2K,4K，出图超快，4K只要70秒，无限并发，非常稳定，支持自定义分辨率，测试1K 0.111,2K 0.129，4K0.193，实际按照你自己的分辨率为准，注意设置的自定义尺寸一定要被16整除

节点名字：Comfly_gpt_image_2_fal

工作流（workflow目录下）：zhenzhen-gpt-image-2-fal.json

令牌分组：default

FAL渠道是预扣制，不是实际扣那么多，看网站左侧接入教程，有图片说明，实际扣费和你选的质量类型，输入图像，还有输出尺寸都有关系


### 20260514


·贞贞的工坊通知（停止注册，以下仅针对有账户用户，目前不会开放注册）

目前已经完全关闭国内在线充值业务，QQ和微信（除原对公用户外）不再处理和回复国内用户相关问题，网站已经全面出海，如果问题以及原用户合规使用的充值请联系下方discord

Discord：https://discord.com/（海外网站），搜索t8star，添加好友，务必发送一条消息，不然我这要半天才能加，有速率限制

联系DISCORD充值，后续微信不再回复相关问题，有问题DISCORD，加DISCORD一定要发一句消息，如果不发我加不了，好友频率上限，微信不再回复

贞贞的AI工坊Discord群组，https://discord.gg/FtzeAFw6（需要先进入这个，否则没法私信我）


### 20260510

为了更好的提供TOKEN服务，网站预计暂时停止注册功能（功能维护），仅提供老用户稳定使用，后续注册开放时间另行通知（暂时还没停止注册，提前通知，老用户稳定使用，正常维护）

### 20260509-1

修复seedance2.0节点的bundle asset的问题
修复suno cover音乐翻唱报错，支持v5.5
其他工作流如果哪个节点报错，对着节点右键刷新或者修复下，可能是参数位移了，重新添加，晚点我检查下

### 20260504-1

gpt-image-2-official-ratio节点应用户要求，比例增加auto选项

### 20260503-2

支持MJ V8.1

### 20260503

支持MJ V8，以及更新工作流

### 20260430

上个版本gpt-image-2-all模型代码未正确推送，已修复

### 20260429-2

新增gpt-image-2-all模型支持，对应功能开发中，4个gpt-image-2相关节点重新，且已支持新模型，工作流也都更新了

### 20260429

抱歉，之前不知道改什么把seedance2.0相关节点都改出问题了，已经修复

### 20260428-2

zhenzhen-gpt-image-2-official_ratio节点增加了response_format格式选择，可以URL或者BASE64，如果参考图过多，建议用URL
修复了gpt-image-2 openai官-优质分组2K/4K的稳定性，目前很稳定了可以尝试
目前报system error主要是OPENAI资源不足，我直接用他们的也几率失败，提示积分失败这个刚修了下，可能还有点问题，还在修，一会网站公告通知进度

### 20260428-1

修复Zhenzhen Doubao_Seedance2_0_AssetIdBundle节点

### 20260427-2

gpt-image-2的default分组直接支持2K，4K，只需要0.04积分，需要最新的节点

### 20260427

更新gpt-image-2-official-ratio的分辨率逻辑，修复一些错误

新增default分组直接支持2K，4K，只需要0.04积分（未实装，正在做最后处理）

### 20260425-1

zhenzhen-gpt-image-2-official_ratio节点输入图从5张调整到16张


### 20260425

zhenzhen-gpt-image-2-official_ratio节点增加skip_error参数

### 20260424-2

新增节点zhenzhen-gpt-image-2-official_ratio，支持全比例分辨率，近似取值，包含特殊比例，如21:9等

新增工作流：zhenzhen-gpt-image-2官方全比例4K版（支持多参）.json


### 20260424-1

更新seedance2.0超时时间从10分钟调整为60分钟，防止部分时间长的返回不成功


### 20260423-2

新增快速判断错误类型并返回错误结果，感谢十字鱼提供代码！

修正zhenzhen-gpt-image-2-官方版多图编辑支持4K.json工作流

### 20260423

节点：zhenzhen-gpt-image-2-official更新，支持最多16图输入

新增工作流：

zhenzhen-gpt-image-2-官方版多图编辑支持4K.json


### 20260422

新增节点：zhenzhen-gpt-image-2-official，这是官方节点，需要修改分组openai优质，用default分组还是走的普通的，务必注意

新增工作流：

gpt-image-2-4K官方版（需要修改分组）.json

### 20260421

新增节点：Zhenzhen_gpt_image_2_S2A，注意一定要用这个新的，这个是异步任务，之前的是chat，只有异步任务失败才会退费，目前0.04积分/次，我们只保留10%的运营毛利

新增工作流：

gpt-image-2-全量版文生图.json

gpt-image-2-全量版图像编辑.json

### 20260420

新增节点：Zhenzhen_gpt_image_2，支持最新gpt-image-2模型，由于该模型并未全量，所以不保证每个图片都是gpt-image-2生成，仅供测试，不是非常推荐

新增工作流

zhenzhen-gpt-image-2图像编辑（非100%）.json

zhenzhen-gpt-image-2文生图(非100%).json

Suno+V5.5顶级纯音乐生成V1(基准0.5_两首歌-贞贞AI工坊).json

### 20260417

seedance2.0节点支持原生native1080p，效果炸裂
目前后端还没匹配，今晚更新，先把节点更新了！

### 20260416

更新支持suno v5.5模型，效果真的太棒了！

新增工作流：zhenzhen-suno-v5.5-excellent.json

另外高允贞新剧4.18上线，大家记得来看哦！


### 20260414

新增节点

Zhenzhen Google Veo3 Lite

支持veo3.1-lite模型及原本的模型，仅支持令牌分组：veo&grok-备用1

新增节点

Zhenzhen Grok3 Video 30S

令牌分组：

veo&grok-备用1

只支持720P 时长可以6-30秒

veo&grok-备用2

支持720和1080P

时长只能10秒和15秒

更新对应的工作流

目前后端可能有点问题，白天我在检查下


### 20260412

seedance2.0支持2k,4k,1080p，更新视频教程

Youtube教程：https://www.youtube.com/watch?v=xR5zyNNYnNk

### 20260411

重写seedance2.0节点逻辑，修复BUG
更新seedance2.0的3个工作流

### 20260410

支持seedance2.0真人ID上传永久复用，修复后端的一些BUG
新增工作流Seedance2.0-asset-upload.json

### 20260409

支持seedance2.0
最新上架2个模型doubao-seedance-2-0-fast-260128，doubao-seedance-2-0-260128

不同的传入，最终价格不同，注意传入参考视频，参考视频的秒数也计入价格

便宜的可以考虑用480P FAST大概0.5算力左右，720P 满血版的大概1算力

支持直接上传真人，也支持传入素材库保存ID永久使用

调用教程（还没完全完善），网站左侧API文档，sdols

更新工作流Seedance2.0-multiref-video-generate.json

（目前节点有可能有点BUG，白天继续修复，目前上传资产有点问题，另外有可能生成成功了， COMFYUI还在跑，可以去网站异步任务的ID下载，白天修复）


### 20260331

Veo3.1模型恢复，提高一定稳定性

### 20260330

香蕉2&Pro默认分组修复，4K依然推荐用优质分组，默认分组可能还不算稳定，还在调整

Gork视频增加资源，提高稳定性

### 20260328

由于 Sora 官方App 下架，default分组下架、暂时仅Sora-vip可用

### 20260323

sora2 default 组恢复，价格恢复0.1 算力，sora pro 也恢复

工作流:

(新版0.1积分-支持真人)Sora2新图生视频V1(贞贞工坊-令牌分组选default) 

https://www.runninghub.cn/post/2036008151446724610/?inviteCode=rh-v1121

(新版0.1积分-支持真人)Sora2新文生视频V1(贞贞工坊-令牌分组选default) 

https://www.runninghub.cn/post/2036011299909410818/?inviteCode=rh-v1121

### 20260317

grok-video-3模型已恢复使用，支持多参，15S，中文配音，分镜头，多宫格等
sora-2模型默认分组已经暂时下架

### 20260317

新增工作流，zhenzhen-grok3-video-multi-imgs-r2v-15s-v2

### 20260316

grok-3-video模型支持类seedance2.0多参，工作流和节点均已更新！

最多支持 7张参考图，需要在 prompt 中描述 @img1 @img2... @img7 ，这是固定格式

例如： @img1 一只T8拿着刀追 @img2 温总

新增工作流，zhenzhen-grok3-video-r2v-Mul-Imgs-15s-v1.json

### 20260304

不好意思，昨天工作太晚刚起来，贞贞的AI工坊早上网站SSL证书过期了，导致API出问题，实在抱歉，已经修复

另外节点修正了一个传参错误，grok-video-3的duration应该传参string，已修正


### 20260303

更新grok video 15秒T2V及R2V工作流，更新新香蕉2工作流

### 20260228

更新Grok3VideoApi节点，目前支持15S视频！漫剧，真人短剧必备！

### 20260227

支持gemini-3.1-flash-image-preview模型，新增节点Zhenzhen Gemini 3.1 Flash Image Edit S2A

更新工作流zhenzhen-gemini-3.1-flash-image-preview_edit_s2a.json

更新工作流zhenzhen-gemini-3.1-flash-image-preview_t2i_s2a.json

### 20260213

已支持 glm-5模型，目前世界级sota存在，支持缓存计费，sora-2模型default 分组暂时恢复可用，sora-2 价格上升至 0.5 一次/15秒

### 20260210

新增sora-2-vip模型，单词1.25 只支持10S，分组选择default，生成成功率90%以上，生成时间150秒左右

新增工作流：zhenzhen-sora2-2-vip-ti2v-recommend.json

### 20260203

支持grok video新模型的10秒功能，增加分辨率选项，支持文生视频和图生视频，支持中文语言，删除老的工作流，新增2个新的工作流

zhenzhen-grok3-video-t2v-v2.json

zhenzhen-grok3-video-i2v-v2.json

### 20260202-2

更新sora2_new节点
进一步加强稳定性

### 20260202

目前sora2进展，
1、目前sora2-vip分组基本可用，但是成本上涨即将涨价
2、sora2的default分组已经开始降低失败率，即将稳定，成本上涨即将涨价
3、sora2_new模型，独立API仅提供漫剧即将违约的朋友，成本价1000条200元，网站公告有联系方式，需要预约，数量有限，纯帮忙

sora2平替：
gork视频模型已经升级，支持多镜头，效果比Sora2还要好，支持直接真人模式，无限并发，NSFW我们已经过滤，支持生成10s，有声音。是sora目前比较合适的平替。完美匹配中文语音，效果炸裂！！如果不会调用的可以看我的comfyui节点，扔给AI！模型名字grok-video-3
视频效果可以看贞贞工坊官网-左侧教程-最上方

### 20260131(晚上8点半通知)

Sora2基本搞定，测了一天了，很稳定，模型请用：sora-2， 分组切换成 sora-vip，消费积分0.33334/次，请自行尝试，，15S，请自行尝试

目前可以用的是Default分组的sora-2-pro模型，支持HD和25S，以及sora-vip分组的sora-2模型

### 20260201

sora2-new模型稳定版已支持自动去水印(非并发comfyui版，支持RH使用)
这几天洛杉矶办事处网络出现一些问题，由于亚太地区海底光缆别切断导致我们骨干网络服务供应商NTT网络性能下降，目前该服务商已暂时停止服务。所波及影响是无论打开我们贞贞的AI工坊或者联通API都需要开启魔法，望周知！

### 20260201

新增了sora2_new节点，需要单独的APIKEY，因为共同的最近风控太厉害了，如果有需要的B站联系我。。稳定
新增了veo3.1-fast模型的支持
新增sora2 new工作流，和原本的APIKEY不通用

### 20260116

暂时取消veo3.1-fast模型，有点问题，等处理后添加，重写veo3.1节点，务必更新！

新增veo3.1-4k工作流

sora2-character角色获取节点新增from_task参数，创建角色可以通过taskid创建

### 20260115

更新支持veo3.1-fast,4k,pro 4k等模型及节点支持，fast 基准0.2 4K 基准0.5 Pro 4K 基准2，工作流不变，只需要选择新模型

更新vidu q2多参工作流：zhenzhen-vidu-q2-multi-ref-i2v.json

Api Setting节点废弃2个不用的接口地址（US,HK）

### 20260112

更新支持minimax hailuo 2.3 I2V图生视频及工作流

更新支持Flux2 max图像编辑及工作流

更新支持Mj niji 7及工作流，注意这个目前不支持用apisetting节点，我下个版本更新，直接输入KEY即可

网站教程顶部增加基础报错教程以及企鹅无限并发整合包

### 20260109

Claude 4.5 opus Default渠道恢复
Veo3.1 恢复
Grok vieo 3 恢复
Sora2正在继续扩容，目前出现超时请重试，我们正在不断扩容！

### 20251219-3

目前由于openai官方问题，sora2的API大批出现问题，等待官方修复，并非我们问题

### 20251219-2

升级gpt-image-1-edit节点，支持最多10图输入和10 mask（Mask我没测试）
新增2个gpt-image-1-edit工作流

### 20251219

新增gemini-3-flash-preview模型
昨天谷歌大香蕉2 Default分组基本一点问题没有，大家可以继续用便宜的分组，优质分组做紧急备用

### 20251218-3

更新gpt-image-1和gpt-image-1-edit节点，支持gpt-image-1.5模型
推荐优质分组基准0.12，Default分组超级慢，不推荐，非异步，目前测试优质分组大概200秒左右出图

### 20251218-2

香蕉2模型的优质分组价格阶梯：1k，2k都是0.42算力额度, 4k单独做了价格：0.555算力额度。默认分组价格保持不变。

### 20251218

重要通知， 谷歌Nano Banana 2(pro) 大香蕉官方低价渠道并发削减导致卡顿，后台排队阻塞严重，现提升 Gemini 优质分组价格，使用高等级 Vetrex 账号，以维持稳定可用；default组得等谷歌调整恢复并发，可用性较差，急的建议尝试调整令牌分组，网站左侧令牌，找到对应的APIKEY编辑，添加gemini优质分组

### 20251217

新增节点wan2_6_API，支持官方百炼的APIKEY，暂时贞贞网站还没上，我测试用的，支持文生和图生视频，工作流已更新到workflow目录下
llm_api节点重写视频识别部分，目前已正常支持视频反推，工作流已更新到workflow目录下

### 20251216-2

修复代码冗余导致的节点加载异常

### 20251216

sora2_character新增from_task参数输入框：可以直接把sora2生成的真人视频的task id直接输入进去创建角色。

### 20251213-2

今天openai服务器问题导致sora2一直失败（应该是GPT5.2太火爆），导致的负载不够，并非我们问题，SORA2只能多抽卡或者等官方恢复后使用，并非我们问题

### 20251213

新增节点zhenzhen_llm_api，支持图像反推，文本扩写，支持Openai兼容格式，可用网站的模型，如需反推的话需要标签带识图的模型
模型选择位置-登录网站-右上角模型价格-搜索或者查找你要的模型，注意标签哦！

### 20251211-2

Sora2 Pro 15S HD版和25S已经恢复使用，节点不变，基准2.5元

### 20251211

Nano-banana-2(Pro) 由于官方并发大幅缩减，目前正在大量增加并发，成本上涨，故NanoBanana Pro价格从0.15上调至0.2基准，gemini 3 pro image preview暂时不变，价格已经生效，望周知

### 20251209

新增Grok3-video节点，支持最新GORK文生视频和图生视频，支持音画同步，支持中文配音，已过滤nsfw内容，合规使用！新增对应的2个工作流
今天下午谷歌砍了并发，导致目前一直分组上限，目前在逐步处理，推荐先用优质分组

### 20251206-2

新增工作流zhenzhen-Nano-Banana-2-Edit-S2A.json，同步转异步，支持异步任务，可在网站后台异步任务查询(nano banana pro)

<img src="https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/s2a.png" width="100%" alt="new node">

### 20251206

新增nano_banana2_edit_S2A节点，支持同步转异步模式，任务可在异步任务中查询了！同时可以通过任务ID回溯下载失败的图片URL地址！另外做了一些异常处理

### 20251205-2

修复veo3.1 component模型问题
新增节点：Zhenzhen_Z_Image_Turbo
工作流晚上回去发

### 20251205

新增Zhenzhen Doubao Seedream4.5节点，可使用豆包4.5，出图速度比大香蕉2快多了，人物一致性好过大香蕉，基准0.15，支持2K和4K
新增zhenzhen-doubao-seedream4_5_image_edit.json工作流

### 20251203

nano_banana2-edit节点新增模型nano-banana-2-2k，nano-banana-2-4k，如果用API调用时候，image_size参数不生效，主要用于由于谷歌问题导致的2K,4K出图变1K问题的备用方案，作为备用模型

上架可灵视频O1模型，Z-image-tubro以及阿里的各种视频模型

### 20251130

以下2个新模型扣费方式不太一样，使用前请注意下，因为都是官方渠道

更新vidu以及Flux2 pro和Flux2 Flex新工作流

Vidu的扣费方式是按照0.04*官方的Cost

flux-2-pro模型，此模型按量付费，不同分辨率不同价格

官方文档：

https://docs.bfl.ai/api-reference/tasks/generate-or-edit-an-image-with-flux2-[pro]

价格计算器：

https://bfl.ai/pricing

### 20251128

上线 Claude 最新模型 claude-opus-4-5-20251101，目前最强的推理模型之一，上架MinMax系列音频模型，上架Flux2 Pro和Flux2 Flex模型，上架Vidu多参，文生，图生，首尾帧模型

SORA2 15S和10S调用变慢的问题，目前OPENAI又改了，所以速度变慢了，在优化，但是速度应该回不到之前速度，每天晚上NANO BANANA PRO速度变慢时候，建议把BASEURL改成US，白天正常的情况下用主站

### 20251127

新增Flux2相关节点，Flux_2_Flex，Flux_2_Pro
新增Vidu相关节点，vidu_img2video，vidu_text2video，vidu_ref2video，vidu_start-end2video

工作流晚上更新

### 20251124-2

Nano Banana 2模型后端进行了调整，基本修复了出白图的问题，调整了格式，可以尝试使用Default或者和优质分组一起用

Nano Banana 2 Edit节点新增AUTO模式，自动跟随图片尺寸比例，已默认

### 20251124

注意，目前令牌分组default负载过大，4K容易出白图，推荐2K
如需4K，在贞贞AI工坊网站左侧令牌-找到自己的令牌编辑，删除Default分组，添加优质分组，成功率大大提高
报错429和报错500都是谷歌负载上限，并不扣费，如果遇到的是提示无法处理图片并扣费，这时候请去网站的日志里，找到对应任务点进去，实际已经生成完毕，目前在排查这个问题

### 20251122

Nano Banana 2模型4K价格下调到基准0.15元(rmb)
Veo3.1及component模型价格从2.025下调到0.3元(rmb)
Veo3.1 Pro模型价格从3元下调到1元(rmb)

### 20251121-2

新增节点：nano_banana2_edit

支持Nano Banana 2多图编辑以及2K，4K高清版

增加工作流：Nano-Banana-2-Edit-T2I-4K.json

增加工作流：Nano-Banana-2-Edit-Multi-I2I-4K.json

可选分辨率以及1K,2K,4K，暂时都是0.2积分

### 20251121

新增Nano-Banana-2模型

目前支持2个模型Gemini-3-Pro-Image-Preview 和 Nano-Banana-2

区别：

Gemini-3-Pro-Image-Preview，适配官方格式级openai chat格式
nano-banan-2：支持chat，支持Openai兼容格式，传送支持2K,4K，API调用参数：mage_size="4K",支持绘图接口同步模式以及异步模式

节点也更新了，但是似乎4K没生效，白天看下在修复

### 20251120

支持nanobanana 2，直接用原本的nanobnana工作流即可，更换下模型！
模型名字gemini-3-pro-image-preview
增加工作流：zhenzhen-nano-banana-V2(Gemini-3-pro-image-preview).json
目前是0.2积分/图

<img src="https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/6.png" width="100%" alt="new node">

### 20251117

增加2个新工作流，分别是Sora2角色创建节点，以及多角色@调用加图片参考混合工作流

zhenzhen-sora2-character-create.json --角色创建，创建将花费0.01积分，只需创建一次，可以无线调用

zhenzhen-sora2-multi-character.json --多角色@调用加图片参考混合

创建我们可以通过图床的URL获取，但是很多图床不支持VIDEO，另外有些哪怕可以上传SORA2也不支持，所以推荐用下面方式：

首先先用Sora2跑一次视频，跑出来的角色的response的MP4地址复制到新节点的URL

常规操作：

URL部分需要用图床，但是不是每个图床都支持，最好的办法， 先用我们的API生成一个SORA2视频，他会有个MP4地址

生成的usename保存下来，后续就可以直接@使用了，支持多角色

比如：https://midjourney-plus.oss-us-west-1.aliyuncs.com/sora/39cf59c1-354f-4ba3-88d6-5abebc14c0b8.mp4

让后复制下即可，就能获得新的USERNAME

timestamps代表获取URL视频的其中几秒中的角色，1,3意思就是1-3秒，以此类推

参考工作流是2角色@加一个参考背景，可支持多角色客串艾特以及多图参考，当然太多肯定也会影响一致性，请适量！

### 20251112

增加3个新工作流，分别是Suno V5歌曲翻唱，Suno V5歌曲续写，Suno V5歌词读取，3个文件已更新到workflow文件夹下，一次出两首歌，如果发现两首歌一样的话，只需要去贞贞AI工坊网页版-左侧的异步任务，点开任务ID，里面下载MP3即可

### 20251111-2

新增Comfly Sora2 Character节点，使用方式是把生成后的username用于放在提示词中 @username 直接调用。可同时使用多个角色客串调用。需要先在sora2中认证创建角色，或者用别人已认证创建过的角色，支持真人！

统一所有的节点分组

### 20251111:

sora2新增创建角色 API，创建角色，后续可在prompt 里 @ 调用，可以同时调用多个角色，调用方式：https://gpt-best.apifox.cn/api-374618722

新增VIDU接口

节点后续更新

### 20251110:

新增sora2-pro优质分组，网站显示有问题，不是次数，是按秒收费，务必注意！还是比较贵的，只有4秒8秒12秒，原本的也能用，但是奥特曼改了每个账号的次数，所以每天次数有限

插件更新suno_cover，suno_upload_extend，suno_upload:节点`:

suno_upload：上传自己的音频文件，获取clip_ip,用于suno_cover和suno_upload_extend节点。上传音频时长必须在6s-60s内。

suno_cover：音乐翻版\修改风格，输入clip_ip(可以是自己上传的，或者在平台生成的音乐的。PS：自己上传的有可能因为跨账号问题不生效。)

suno_upload_extend：音频续写，输入clip_ip(可以是自己上传的，或者在平台生成的音乐的)

示例工作流后续更新

### 20251106:

增加新节点sora2_openai
是官方格式的节点，暂时只支持图生视频，不支持文生视频

所有Sora2节点新增参数，防止生成视频泄露，已经内置，不需要手动设置

### 20251030:

修正最新comfyui内核节点加载报错的问题

### 20251024-2:

RunningHub上所有API相关工作流均已更新，如果发现有漏网之鱼请B站或者youtube留言发链接，我会及时处理

### 20251024:

更新sora2-chat节点，速度更快，目前只支持横版，竖版15S非HD视频！不支持HD和25S，更稳定

所有工作流全部做了更新，请下载新工作流，搭建方式有所区别

新增sora2-chat对应工作流

另外Sora2-chat节点，生成后可以下载GIF以及视频，在Comfyui节点会生成如下链接，请从控制台中查找

<img src="https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/4.png" width="100%" alt="new node">

然后链接复制到浏览器打开，如下也可以下载和分享

<img src="https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/5.png" width="60%" alt="new node">

### 20251023:

<img src="https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/3.png" width="100%" alt="new node">

新增节点api setting
由于昨天网站被攻击，昨天半夜已经修复，防止再出现类似问题，增加多个可选接口，目前有1个主站，一个美国站，一个香港站，还有个自定义IP接口，RH的工作流需要晚上更新，本地直接改下节点即可

### 20251020-2:

修复上个版本NananaBanana图像编辑比例不生效问题
新增12个包括nanobanana以及veo3,veo3.1的工作流

veo3特价模型基准1.5RMB/8S，模型名字：
veo3 文生视频
veo3-fast 文生视频
veo3-fast-frames 图生视频

Veo3 Pro模型3RMB/8S，模型名字：
veo3-pro 文生视频
veo3-pro-frames 图生视频
高质量模式，价格也高一点

Veo3.1 特价模型基准1.5RMB/8S，模型名字：
veo3.1 文生视频，图生视频
veo3.1-components 文生视频，图生视频，多参1-2张
注意veo3.1-components，支持多图参考，Veo3.1支持首尾帧

Veo3.1 Pro模型基准3RMB/8S，模型名字：
veo3.1-pro  文生视频，图生视频，首尾帧
高质量模式，价格也高一点

注意模型价格可能根据情况调整，实际价格以https://ai.t8star.org/register?aff=dP7j 为准

### 20251020:

Nano-banana 由于长期风控原因，将于 10.20 日 中午12点涨价至 0.08/次；
官方模型(gemini-2.5-flash-image)价格不变
gemini-2.5-flash-image和gemini-2.5-flash-image-preview模型有概率不出图，只支持chat格式

nano-banana节点已更新，只有edit节点才支持尺寸选择。

Veo3.1节点更新，支持新模型veo3.1，价格不变

工作流一会更新

### 20251018:

目前模型分为sora-2和sora-2-pro版

sora-2 偶发性出水印，价格基准0.1RMB，不支持HD，可选10S和15S，支持横版竖版，画面会有闪烁
sora-2 Pro，无水印，基准价格1.7RMB，10S和15S支持HD，25S不支持HD，支持横版竖版，无闪烁画面，HD非常清晰，非HD一般清晰

务必注意25S不要和HD同时开！

25S 大概需要30分钟
15S HD大概需要20分钟
10S 非HD大概5分钟左右
15S 非HD大概10分钟左右

由于并发压力不同，以上时间仅供参考

更新了6个最终版工作流，可以直接使用

Youtube教程：https://www.youtube.com/watch?v=bc8b5ZxPvJE

### 20251017-2:

修复了sora-2-pro模型，其中10S和15S支持HD同时开启，25S不支持HD，务必注意！基准都是1.7RMB，无论是不是HD或者是不是25S，25S目前测试下来需要1400秒左右，非常久，务必注意
sora-2模型，是普通版模型，可以输出15S，支持横版竖版，时间预计5-10分钟，基准价格0.1RMB
修改了后台的超时等待时间，从1200秒提高到了3000秒，节点也对应修复

再说一遍，务必注意，HD不支持25S！！！

### 20251017:

更新了工作流，删除老的工作流
目前15S没问题，时间有所延长
25S和HD有点问题，暂时先不要用，白天排查

### 20251016-3:

注意，Sora2更新节点后15S不要开HD，否则会报错！25S才能开HD！

### 20251016-2:

修改Sora2的最大重试次数

### 20251016:

支持Sora2 HD 25S 以及 普通版 15S，无水印，节点已更新，工作流重新拉一下节点即可
Veo3.1已支持，节点明天更新
NanoBanan自定义分辨率已更新，节点明天更新

### 20251014-2:

由于sora2 HD 15S非常需要时间（官方也很慢），将重试时间从120S-调整到180S，目前测试下来大部分在150S-160S时候成功，偶尔也有180S没成功情况
节点超时不代表一定失败，请从贞贞AI工坊-左侧异步任务，点进去可以看看到，点对应任务的蓝色数字链接，从里面下载MP4即可，如果超时会提示超时，超时失败会退费
Sora普通版0.1积分，SORA HD 15S 1.7积分

### 20251014:

删除2个老的SORA2工作流，老版本HD和15S模型下架
sora_video2-portrait-15s 模型下架
sora_video2-landscape-15s 模型下架
sora_video2-portrait-hd-15s 模型下架
sora_video2-landscape-hd-15s 模型下架

新的模型请用：sora-2-pro
工作流：sora2-plus-new-15shd.json

这个版本质量非常高，但是跑起来非常慢，15S差不多10分钟，HD还要单独8分钟，也就是跑一次至少20分钟左右，且有失败概率，如果Comfyui超时了，请去网站查看下异步任务，看看原因，正常失败会退积分。

## 演示视频

[观看项目演示视频](https://github.com/T8mars/Comfyui-zhenzhen/blob/main/pic/ma.mp4)

### 20251010:

Comfly_sora2:节点,新增sora-2-pro模型，目前基准1.7，目前出视频速度较慢，无水印，支持15秒以及HD，工作流同步更新，workflow目录下sora2-plus-new-15shd.json

### 20251009:

Comfly_sora2:节点: 新增sora2视频模型节点，新节点支持直接video combine了，不用再复制链接了！目前无水印，生成最多10s普通画质视频，hd和15s暂时无法使用请知晓。

### 20251005:

更新新节点:OpenAi sora api plus：支持4个新模型，支持15秒时长

上面2个1080P，下面2个是HD，国庆期间依然粉丝价格0.01人民币一个视频

sora_video2-portrait-15s

sora_video2-landscape-15s

sora_video2-portrait-hd-15s

sora_video2-landscape-hd-15s


目前国庆期间依然15S依然是0.01元RMB，给大家玩，祝大家中秋快乐！

更新新工作流：Sora2-Plus-15s-HD.json，15秒专属工作流，支持HD，支持横版及竖版

### 20251002-3：

新版节点可以用以下5个模型，支持横版，复制到节点的model上即可，国庆期间PRO模型也是0.01元RMB，国庆礼物，祝大家国庆玩得开心

竖版高清模型：sora_video2-portrait-hd
横版高清模型：sora_video2-landscape-hd
新版竖版模型：sora_video2-portrait
新版横版模型：sora_video2-landscape
老板竖版模型：sora_video2
更新节点以及示例工作流--Sora2-hd.json

### 20251002-2：

Sora2 Api目前并发较高，如反复出现500代码且报错代码为401，通常是这个APIKEY首先，重新新建一个令牌一般即可解决

20251002：

新增Sora2节点，国庆期间每个10秒视频仅0.01元，目前保存视频节点有点问题，保存video_url，然后复制到浏览器保存视频即可

20250924：

`Comfly_suno:节点`: 新增v5模型


### 20250918：

`Comfly_suno:节点`: 新增Comfly_suno_description，Comfly_suno_lyrics，Comfly_suno_custom三个节点
简单描述生成歌曲，生成歌词，自定义生成歌曲三个节点。

`Comfly_Doubao_Seedream_4节点`: 节点新增自定义尺寸。在aspect_ratio选择Custom，然后可以在width和height自定义。


### 20250911：

`Comfly_Googel_Veo3:节点`: Veo 模型大幅降价，文生视频支持设置横、竖屏


### 20250909：

`Comfly_Doubao_Seedream_4节点`: 新增节点："Comfly Doubao Seedream4.0


### 20250903：

`Comfly_gpt_image_1_edit节点`: 参数新增input fidelity，partial_images参数

### 20250902：

`Comfly_nano_banana_edit节点`: 新增节点Comfly_nano_banana_edit，这个可以选择生成图片的尺寸，模型只能是：nano-banana
文生图下尺寸才能生效，图生图不生效。

### 20250829：

`Comfly_MiniMax_video节点`: 新增节点Comfly_MiniMax_video，支持海螺ai全部视频模型，支持最新首尾帧。
具体模型能力和参数选择请查看官方文档，避免使用错误：
https://platform.minimaxi.com/document/video_generation?key=66d1439376e52fcee2853049


### 20250828：

目前官方返无图的可能性比较高，所以需要你开魔法，并且节点在美国（我测试这样的情况基本没有问题，有问题加群）

`Comfly_nano_banana_fal节点`: 新增节点Comfly_nano_banana_fal，这个可以生成1到4张图片，nano-banana为文生图模型。
nano-banana/edit为图生图模型（图生图模型会产生额外的图片上传费用，具体可以看网站日志，在网站异步任务也可查看任务信息）

`Comfly_nano_banana节点`: 新增模型nano-banana选项，这个模型不容易被识别成对话模型，

### 20250827：

`Comfly_nano_banana节点`: 新增节点：Comfly_nano_banana（文生图，图生图，支持多图参考编辑），
谷歌最强编辑模型：gemini-2.5-flash-image-preview，
有默认和gemini优质两个分组。价格比官方便宜很多。可以在cherrystudio里面的newapi供应商填写我的api中转站调用模型使用。


### 20250819：

`qwen image_edit节点`: 新增千问图片编辑节点：Comfly_qwen_image_edit，价格0.1.
可以自定义尺寸（size选择Custom后，在Custom_size输入分辨率即可，例如1280x720）。
num_images生成图片数量是1到4张，注意api计算是按照图片张数来的，生成越多，api消费就多。

### 20250814：

`doubao节点`: 新增节点：Comfly_Doubao_Seedream和Comfly_Doubao_Seededit都是3.0模型


### 20250807：

`qwen image节点`: 新增千问绘图节点：Comfly_qwen_image，价格全网最低~
可以自定义尺寸（size选择Custom后，在Custom_size输入分辨率即可，例如1280x720）。
num_images生成图片数量是1到4张，注意api计算是按照图片张数来的，生成越多，api消费就多。

### 20250731：

`mj 换脸节点`: 新增mj换脸节点：Comfly_Mj_swap_face，修复mju，mjv节点bug。


### 20250729：

`kling 可灵节点`: 新增可灵多图参考视频节点：Comfly_kling_multi_image2video，最多支持4个参考图，只支持1.6模型。
新增2.1模型选择。 

### 20250722：

`mj video延长节点`: 新增mj视频延长节点：Comfly_mj_video_extend，一次生成4个视频，按次收费。

task id是接入上一次生成视频的task id 输出内容。
index 是选择延长上一次生成的4个视频里面的哪一个做为延迟，范围是0,1,2,3，对应的是第一，二，三，四视频
视频最多延长4次，一次延长4s。

### 20250722：

`mj video节点`: 新增mj视频节点：Comfly_mj_video，一次生成4个视频，按次收费。 


20250716：删除了Comfly_kling_videoPreview节点，视频节点的video输出接口可以直接连接comfyui本体的save video节点。

20250714：

`Googel veo3节点`: veo3谷歌视频，新增veo3-fast-frames模型，图生视频


### 20250630：

`Googel veo3节点`: 

新增Comfly_Googel_Veo3节点，文生视频模型：veo3，veo3-fast，veo3-pro。图生视频模型：veo3-pro-frames。 
enhance_prompt开关：
是否优化提示词，一般是false；由于 veo 只支持英文提示词，所以如果需要中文自动转成英文提示词，可以开启此开关。
目前4个模型都是自动生成带音效的。无法手动关闭，并且不支持选择生成视频尺寸，默认都是生成横幅视频。


### 20250627：

`Flux节点`: Comfly_Flux_Kontext，Comfly_Flux_Kontext_Edit两个节点新增flux-kontext-dev模型


### 20250613：

`Flux节点`: 新增bfl官方节点：Comfly_Flux_Kontext_bfl节点，价格不变

### 20250611：

`Flux节点`: Comfly_Flux_Kontext_Edit节点支持设置出图数量（1-4张范围），这个节点不会消耗上传图片费用，直接传入图片即可，
           跟Comfly_Flux_Kontext一样，就是上传图片不会扣费，图片输入支持base64图片编码格式，可以做为稳定性的备用节点。

### 20250601：

`Flux节点`: Comfly_Flux_Kontext节点支持设置出图数量（1-4张范围），支持多图输入。
已经支持对上一次生成的图片再次提示词编辑（但只有当出土数量选择1时才可以使用这个。


### 20250526：

`Jimeng即梦视频节点`: 新增ComflyJimengVideoApi节点。即梦视频，按次收费，5s是0.6元，10s是1.2元。
<details>
<summary>查看更新/Update </summary>  
 
![75ae4f4c3b061c0a7f7d1b1eb1b0264](https://github.com/user-attachments/assets/a8533eef-8233-4c35-ab1b-c9a26d5ddf72)

</details> 

### 20250518：

`Flux节点`: 新增Comfly_Flux_Kontext节点，支持：flux-kontext-pro和flux-kontext-max模型，按次收费：pro模型大约0.096元，max大约0.192元，比官方便宜很多。


20250518：

`Kling节点`: 可灵节点新增kling-v2-master的可灵2.0模型。价格很贵，按需使用。

20250429：

`Chatgpt节点`: Comfly_gpt_image_1_edit新增chats输出口，输出多轮对话。
新增clear_chats,当为Ture的时候，只能image输入什么图片修改什么图片，不支持显示上下文对话。
当为Flase的时候，支持对上一次生成的图片进行二次修改。支持显示上下文对话。并且支持多图模式下新增图片参考。

<details>
<summary>查看更新/Update </summary>  
 
![2eaf76b077612170647f6861e43e2af](https://github.com/user-attachments/assets/1c4c484f-c3c6-48c6-96c5-58c4ef4e59d5)

![6a43cb051fece84815ac6036bee3a4c](https://github.com/user-attachments/assets/f0fbf71e-8cfb-448e-87cd-1e147bb2f552)

</details> 

20250425：


`Chatgpt节点`: 
新增Comfly_gpt_image_1和Comfly_gpt_image_1_edit官方gpt_image_1模型api接口节点。

模型名都是gpt_image_1，区别只是分组不同：

一共四个分组：default默认分组为官方逆向，价格便宜，缺点就是不稳定，速度慢。按次收费。不支持额外参数选择。这个分组的apikey只能用于ComflyChatGPTApi节点。

其他三个组都是官方api组，最优惠的目前是ssvip组。分组需要再令牌里面去修改选择。这3个官方分组优点就是速度快，稳定性高。支持官方参数调整。
缺点就是贵，但是也比官方便宜。大家可以按照自己的情况选择。这3个分组的令牌的apikey只能用在下面2个新节点上面！！！

1. Comfly_gpt_image_1 节点：文生图，有耕读参数调整，支持调整生图限制为low。

2. Comfly_gpt_image_1_edit 节点：图生图，支持mask遮罩，支持多图参考。

<details>
<summary>查看更新/Update </summary>  
 
![3bc790641c44e373aca97ea4a1de47e](https://github.com/user-attachments/assets/1a7a0615-46e5-46b3-af04-32246a23d6f4)

![5efe58fcf7055d675962f40c1ad1cbb](https://github.com/user-attachments/assets/8a90eab5-4242-43bb-ae01-74493b90b6ce)

</details> 

20250424：
`Chatgpt节点`: ComflyChatGPTApi节点新增官方gpt-image-1，按次计费 0.06，
旧版的gpt4o-image，gpt4o-image-vip，sora_image, sora_image-vip可以做为备选。首选gpt-image-1。

`jimeng即梦节点`: 即梦的ComflyJimengApi节点新增参考图生成图片，image url图片链接参考生成图片。
注意：参考图生成图片会额外消耗上传图片的token费用（具体根据你图片大小来，大部分都是0.000几到0.00几元不等。图片链接有时效性，不做长期储存），
这个只适用于你没有image url图片链接的前提下使用。
如果你有image url图片链接，就直接填写在image url里面既可以。

<details>
<summary>查看更新/Update </summary>  
 
![e1abc11e855680b70985ec9f339a967](https://github.com/user-attachments/assets/6d77c103-d35a-4c6b-804a-4b5add172bcf)

![307e5ea0d789b785fd0a60f01f2b8cf](https://github.com/user-attachments/assets/5c8a7984-ae5e-4cbf-aa47-b09bc7e6f8d6)

</details> 

### 20250422：
`Chatgpt节点`: ComflyChatGPTApi节点新增chats输出口，输出多轮对话。
新增clear_chats,当为Ture的时候，只能image输入什么图片修改什么图片，不支持显示上下文对话。
当为Flase的时候，支持对上一次生成的图片进行二次修改。支持显示上下文对话。

<details>
<summary>查看更新/Update </summary>  

![cad243f2bf4a3aa11163f1a007db469](https://github.com/user-attachments/assets/ef0f6a34-3de7-42a2-8543-c1930575e1bb)

![bd6493050affdf156143c8dc5286988](https://github.com/user-attachments/assets/0906caf3-35ec-4061-bfc9-5f611a19abf2)

![e5b3d375b700dcbf921b12a8aa527c4](https://github.com/user-attachments/assets/75537100-e5d2-403c-b2e0-1f662680092f)


</details> 
