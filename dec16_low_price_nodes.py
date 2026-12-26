"""December additions for the Seedance Low Price channel."""
import json
from math import isfinite
from pathlib import Path
import re

from . import nov21_low_price_nodes as shared
from .dec06_low_price_nodes import _Image, URL, refs, video_material, video_seconds
from .kling_v4_low_price_nodes import probe_video
from .h3_comfy_contracts import slots as connected_images
from .nov21_contracts import audio_bytes, choice, image_bytes, public_url
from .nov21_low_price_nodes import Error, OPTIONS, _LegacyVideoNode, api, combo, slots

PIX="pixverse-v7"
IDEOGRAM="zhenzhen-ideogram-4.6"
KLING=["kling-v4.5-preview-t2v","kling-v4.5-preview-i2v"]
DRAFT="kling-v4.5-preview-draft-to-video"
MIAO="comfyui-miaoshou-segment-video"
PIX_RATIOS=["auto","16:9","4:3","3:2","21:9","1:1","9:16","3:4","2:3"]
K_RATIOS=["adaptive","21:9","16:9","4:3","1:1","3:4","9:16"]
IDEOGRAM_RATIOS=["3:4","1:1","2:3","3:2","4:3","9:16","16:9","21:9"]
MODES=["auto","text","frame","reference"]
PROMPT=("STRING",{"default":"","multiline":True})
BOOL=("BOOLEAN",{"default":False})

def shape(value, label, max_bytes, *, shortest=1, longest=None, ratio=None):
    binary=image_bytes(value,label,max_bytes)
    h,w=int(value.shape[1]),int(value.shape[2])
    if min(h,w)<shortest or longest is not None and max(h,w)>longest or ratio and not ratio[0]<=w/h<=ratio[1]:
        raise Error(f"{label} dimensions do not meet the model limits")
    return binary

def prompt(values, length, strict=False):
    value=values.get("prompt","")
    if not isinstance(value,str) or (length is not None and len(value.strip())>length) or strict and not value.strip():
        raise Error("Invalid or empty prompt")
    return value.strip()

def boolean(values,name):
    value=values.get(name,False)
    if type(value) is not bool:
        raise Error(f"{name} must be boolean")
    return value

def video_stats(blob, name):
    try:
        data=probe_video(blob,name.rsplit(".",1)[-1])
        if not isfinite(data["duration"]) or data["duration"]<=0:
            raise ValueError("invalid duration")
        return data
    except Exception as exc:
        raise Error(f"Cannot decode or read duration for {name}") from exc

def dictionaries(tree):
    # The provider wraps older task endpoints in one or two data objects.
    current=tree
    for _ in range(4):
        if not isinstance(current,dict):
            break
        yield current
        current=current.get("data")

def run_task(prepared, config, progress):
    body, attachments=prepared
    for i,(field,name,mime,blob) in enumerate(attachments,1):
        url=api.upload_media(blob,name,mime,config)
        if not public_url(url,https=True):
            raise Error("Upload did not return a public HTTPS URL")
        target=body if field=="images" else body["metadata"]
        target.setdefault(field,[]).append(url)
        progress(15*i/len(attachments))
    task,_=shared.submit_kling_task(body,config,label=body["model"])
    progress(20)
    final=shared.poll_kling_task(task,config,label=body["model"],on_progress=lambda p:progress(20+p*.70))
    return task,final


class PixVerseV7(_LegacyVideoNode):
    DESCRIPTION="文生、单图首帧和混合参考。参考模式至少有一张图或一段视频；音频不能单独使用。"
    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{"prompt":PROMPT,"generation_type":combo(MODES),
            "seconds":("INT",{"default":5,"min":3,"max":60}),
            "resolution":combo(["480p","720p","1080p","2k"],"720p"),"ratio":combo(PIX_RATIOS),
            "generate_audio":BOOL,"nsfw_check":BOOL},"optional":{
                **slots("image",30,"IMAGE"),**slots("video",5,api.VIDEO_TYPE),**slots("audio",5,api.AUDIO_TYPE),**OPTIONS}}

    @staticmethod
    def plan(values,strict=False):
        from .h3_comfy_contracts import slots as connected
        i=connected(values,"image",30); v=connected(values,"video",5); a=connected(values,"audio",5)
        chosen=choice(values,"generation_type",MODES)
        inferred="reference" if v or a or len(i)>1 else "frame" if i else "text"
        mode=inferred if chosen=="auto" else chosen
        if mode=="text" and (i or v or a):
            raise Error("Text mode does not accept media")
        if mode=="frame" and (v or a or len(i)>1 or strict and not i):
            raise Error("Frame mode requires a single first-frame image")
        if strict and mode=="reference" and not (i or v):
            raise Error("Reference mode requires an image or video, not audio alone")
        text=prompt(values,5000,strict and mode!="frame")
        if strict and mode=="reference":
            for family,group in (("image",i),("video",v),("audio",a)):
                if any(not 1<=int(n)<=len(group) for n in re.findall(r"@"+family+r"([0-9]{1,3})\b",text,re.I)):
                    raise Error(f"Prompt references a missing @{family} index")
        metadata={"resolution":choice(values,"resolution",("720p","480p","1080p","2k")),
                  "generate_audio":boolean(values,"generate_audio")}
        if chosen!="auto":
            metadata["generation_type"]=chosen
        ratio=choice(values,"ratio",PIX_RATIOS)
        if mode!="frame" and (ratio!="auto" or mode=="reference"):
            metadata["ratio"]=ratio
        payload={"model":PIX,"seconds":video_seconds(values,3,60,5),"metadata":metadata,
                 "nsfw_check":boolean(values,"nsfw_check")}
        if text:
            payload["prompt"]=text
        return payload,(i,v,a)

    def prepare(self,values):
        body,(images,videos,audios)=self.plan(values,True)
        prepared=[("images",f"image{index}.png","image/png",shape(item,f"image{index}",10_000_000,longest=4096))
                  for index,item in images]
        vid=video_material([(f"video{index}",item) for index,item in videos])
        total=0
        for _,name,_,data in vid:
            stats=video_stats(data,name)
            if len(data)>50_000_000 or max(stats["width"],stats["height"])>1920 or stats["duration"]<3:
                raise Error("Each video must be at least 3 s, at most 50 MB and no side greater than 1920 px")
            total+=stats["duration"]
        if total>30:
            raise Error("Total video-reference duration may not exceed 30 s")
        total=0
        for index,item in audios:
            raw=audio_bytes(item,15_000_000)
            seconds=item["waveform"].shape[-1]/item["sample_rate"]
            if seconds<3:
                raise Error("Each audio reference must be at least 3 seconds")
            total+=seconds
            prepared.append(("audio_urls",f"audio{index}.wav","audio/wav",raw))
        if total>30:
            raise Error("Total audio-reference duration may not exceed 30 s")
        return body,prepared+vid


class Ideogram46(_Image):
    DESCRIPTION="文生图或连接 1–6 张参考图编辑。每次输出一张图。"
    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{"prompt":PROMPT,"ratio":combo(IDEOGRAM_RATIOS),
            "resolution":combo(["1k","2k","4k"])},
            "optional":{**slots("image",6,"IMAGE"),**OPTIONS}}

    @staticmethod
    def plan(values,strict=False):
        from .h3_comfy_contracts import slots as connected
        return ({"model":IDEOGRAM,"prompt":prompt(values,None,strict),
                 "metadata":{"ratio":choice(values,"ratio",IDEOGRAM_RATIOS),
                             "resolution":choice(values,"resolution",["1k","2k","4k"])}},
                [(f"image{i}",v) for i,v in connected(values,"image",6)])


def kling_prompt(values,required):
    text=prompt(values,52000,required)
    latin=sum(c.isascii() for c in text)
    if latin*22000+(len(text)-latin)*52000>52000*22000:
        raise Error("Kling 4.5 Preview prompt exceeds the weighted text budget")
    return text

def draft_id(value, strict=False):
    if not isinstance(value,str):
        raise Error("Draft task ID must be text")
    value=value.strip()
    if (value or strict) and not re.fullmatch(r"[A-Za-z0-9_-]{1,150}",value):
        raise Error("Enter a completed Kling 4.5 Preview draft task ID, not a URL")
    return value

def ready_draft(final,expected):
    for item in dictionaries(final):
        for block in (item, item.get("metadata"), item.get("content")):
            if isinstance(block,dict) and block.get("draft_task_id"):
                value=draft_id(block["draft_task_id"],True)
                if value!=expected:
                    raise Error("The returned draft ID differs from the preview task ID")
                return value
    return ""


class Kling45Preview(_LegacyVideoNode):
    DESCRIPTION="480p 为样片；完成后可把 draft_task_id 接到样片转正片节点。frame 接首帧和可选尾帧；reference 接 1–9 张参考图，提示词用图1、Image 2 等按顺序引用。"
    RETURN_TYPES=_LegacyVideoNode.RETURN_TYPES+("STRING",)
    RETURN_NAMES=_LegacyVideoNode.RETURN_NAMES+("draft_task_id",)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{"model":combo(KLING),"prompt":PROMPT,
            "seconds":("INT",{"default":5,"min":4,"max":45}),"resolution":combo(["1080p","480p"]),
            "ratio":combo(K_RATIOS),"watermark":BOOL},
            "optional":{"first_frame":("IMAGE",),"last_frame":("IMAGE",),**OPTIONS,
                        "generation_type":combo(["frame","reference"]),**slots("image",9,"IMAGE")}}

    @staticmethod
    def plan(values,strict=False):
        model=choice(values,"model",KLING)
        mode=choice(values,"generation_type",["frame","reference"])
        first,last=values.get("first_frame"),values.get("last_frame")
        refs=connected_images(values,"image",9)
        text=kling_prompt(values,strict)
        # Keep the old watermark widget position, but the new endpoint forbids the field.
        metadata={"resolution":choice(values,"resolution",["1080p","480p"])}
        ratio=choice(values,"ratio",K_RATIOS)
        frames=[(name,v) for name,v in (("first",first),("last",last)) if v is not None]
        if model.endswith("-t2v"):
            if frames or refs:
                raise Error("Text-to-video does not accept image inputs")
        elif mode=="frame":
            if refs or (strict and first is None):
                raise Error("Frame mode needs first_frame and optionally last_frame, not numbered references")
            metadata["generation_type"]="frame"
        else:
            if frames or (strict and not refs):
                raise Error("Reference mode needs 1–9 numbered images instead of frame inputs")
            if strict:
                valid={str(i) for i in range(1,len(refs)+1)}
                for tag in re.findall(r"(?:图|\bImage)\s*([0-9]+)",text,re.IGNORECASE):
                    if tag.lstrip("0") not in valid:
                        raise Error("The prompt references a missing image")
            metadata["generation_type"]="reference"
            frames=[(f"image{i}",v) for i,v in refs]
        if metadata.get("generation_type")!="frame" and ratio!="adaptive":
            metadata["ratio"]=ratio
        return {"model":model,"seconds":video_seconds(values,4,45,5),"metadata":metadata,"prompt":text},frames

    def prepare(self,values):
        body,frames=self.plan(values,True)
        materials=[]
        for label,frame in frames:
            data=image_bytes(frame,label,30*1024**2)
            if frame.shape[1]*frame.shape[2]>32_000_000:
                raise Error("Kling 4.5 supports up to 32 million pixels per image")
            materials.append(("images",label+".png","image/png",data))
        return body,materials

    def run(self,prepared,config,progress):
        task,final=run_task(prepared,config,progress)
        url=api.extract_legacy_video_url(final)
        video=api.download_video(url)
        ready=ready_draft(final,task) if prepared[0]["metadata"]["resolution"]=="480p" else ""
        progress(100)
        result=shared.result((video,url),task,final,[url])
        result["result"]+=(ready,)
        return result

    def error_result(self,message):
        error=super().error_result(message)
        error["result"]+=("",)
        return error


class Kling45Draft(_LegacyVideoNode):
    DESCRIPTION="连接本账号 14 天内成功的新版 480p 样片 draft_task_id 转为 1080p。自动继承多图参考、首尾帧、提示词、画幅和时长，不重复上传。"

    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{"draft_task_id":("STRING",{"default":""})},"optional":OPTIONS.copy()}

    @staticmethod
    def plan(values,strict=False):
        return {"model":DRAFT,"metadata":{"draft_task_id":draft_id(values.get("draft_task_id",""),strict)}}

    def prepare(self,values):
        return self.plan(values,True),[]


def segment_urls(final):
    for row in dictionaries(final):
        content=row.get("content")
        if not isinstance(content,dict) or "video_urls" not in content:
            continue
        result=content["video_urls"]
        if not isinstance(result,list) or not result or any(not public_url(url,https=True) for url in result):
            raise Error("Invalid segment URLs")
        return result
    raise Error("The segmentation response lacks the complete ordered video_urls list")


class MiaoshouSegment(_LegacyVideoNode):
    DESCRIPTION="自动切分镜头，按原顺序保存所有 MP4；输出片段无音轨。源视频仅一段，不超过 120 秒。"
    COMFLY_CONCURRENT_DISABLED=True
    RETURN_TYPES=(api.VIDEO_TYPE,"STRING","INT","STRING","STRING","STRING")
    RETURN_NAMES=("videos","video_urls","clip_count","local_paths","task_id","response")
    OUTPUT_IS_LIST=(True,False,False,False,False,False)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required":{},"optional":{"video1":(api.VIDEO_TYPE,),"video_url":URL,**OPTIONS}}

    @staticmethod
    def plan(values,strict=False):
        remote,local=refs(values,"video",1)
        if strict and not (remote or local):
            raise Error("Connect one local MP4/MOV or supply one public HTTPS video URL")
        return {"model":MIAO,"metadata":{"video_url":remote} if remote else {}},local

    def prepare(self,values):
        body,local=self.plan(values,True)
        materials=video_material(local)
        for _,name,_,blob in materials:
            if video_stats(blob,name)["duration"]>120:
                raise Error("The source video is longer than 120 seconds")
        return body,materials

    def run(self,prepared,config,progress):
        task,final=run_task(prepared,config,progress)
        urls=segment_urls(final)
        videos,paths=[],[]
        for i,url in enumerate(urls,1):
            video=api.download_video(url)
            path=video.get_stream_source() if hasattr(video,"get_stream_source") else video
            videos.append(video)
            paths.append(str(Path(path).resolve()))
            progress(90+10*i/len(urls))
        return {"ui":{"text":[f"{len(videos)} MP4 clips saved in original order."]},
                "result":(videos,json.dumps(urls),len(videos),json.dumps(paths),task,json.dumps(final,ensure_ascii=False))}

    def error_result(self,message):
        return {"ui":{"text":[message]},"result":([],"[]",0,"[]","",json.dumps({"error":message}))}


KEYS=("T8Zhenzhen_PixVerse_V7_LowPrice","T8Zhenzhen_Ideogram_46_LowPrice",
      "T8Zhenzhen_Kling_45_Preview_LowPrice","T8Zhenzhen_Kling_45_Draft_To_Video_LowPrice",
      "T8Zhenzhen_Miaoshou_Segment_Video_LowPrice")
CLASSES=(PixVerseV7,Ideogram46,Kling45Preview,Kling45Draft,MiaoshouSegment)
TITLES=("PixVerse V7（平价小屋）","Ideogram 4.6（平价小屋）","Kling 4.5 Preview（平价小屋）",
        "Kling 4.5 样片转正片（平价小屋）","妙手视频镜头切分（平价小屋）")
