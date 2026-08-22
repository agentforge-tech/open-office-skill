#!/usr/bin/env python3
from __future__ import annotations

import sys as _sys
from pathlib import Path as _P
# 移除脚本自身目录与 cwd，避免遮蔽标准库模块（如 inspect）
_self_dir = str(_P(__file__).resolve().parent)
_sys.path = [p for p in _sys.path if p not in ("", _self_dir)]

import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import RUNTIME_PYTHON
from pptx import Presentation
p=argparse.ArgumentParser();p.add_argument("input");a=p.parse_args();prs=Presentation(a.input);issues=[]
def area_overlap(a,b):
    l=max(a.left,b.left);t=max(a.top,b.top);r=min(a.left+a.width,b.left+b.width);bot=min(a.top+a.height,b.top+b.height)
    if r<=l or bot<=t:return 0
    return (r-l)*(bot-t)
for si,slide in enumerate(prs.slides,1):
    shapes=list(slide.shapes)
    for sh in shapes:
        if sh.left<0 or sh.top<0 or sh.left+sh.width>prs.slide_width or sh.top+sh.height>prs.slide_height:
            issues.append({"slide":si,"type":"out_of_bounds","shape":sh.name})
        if getattr(sh,"has_text_frame",False) and len(getattr(sh,"text",""))>900:
            issues.append({"slide":si,"type":"high_text_density","shape":sh.name,"chars":len(sh.text)})
    for i in range(len(shapes)):
        for j in range(i+1,len(shapes)):
            ov=area_overlap(shapes[i],shapes[j]);small=min(shapes[i].width*shapes[i].height,shapes[j].width*shapes[j].height)
            if small and ov/small>.65 and getattr(shapes[i],"text","").strip() and getattr(shapes[j],"text","").strip():
                issues.append({"slide":si,"type":"heavy_overlap","a":shapes[i].name,"b":shapes[j].name,"ratio":round(ov/small,3)})
print(json.dumps({"issues":issues,"count":len(issues)},ensure_ascii=False,indent=2))
