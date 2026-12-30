assert(p and p:GetName()=="AURA - Five Studies")
local mp=p:GetMediaPool()
r:OpenPage("edit")
local tl=assert(mp:CreateEmptyTimeline("World Shift • Continuum"))
local z=tl:GetStartFrame()
local function bin()
 local result={}
 for _,it in ipairs(mp:GetRootFolder():GetClipList()) do result[it:GetName()]=it end
 return result
end
local function put(v,start,len,tr,a,linked)
 local desc={mediaPoolItem=assert(v),startFrame=a or 0,endFrame=(a or 0)+len,recordFrame=z+start,trackIndex=tr}
 if not linked then desc.mediaType=1 end
 local it=assert(mp:AppendToTimeline({desc})[1],"placement "..start)
 if it:GetDuration()~=len then it:SetEnd(it:GetStart()+len) end
 assert(it:GetStart()==z+start and it:GetDuration()==len,"duration "..start)
 return it
end
local base=root.."Cinema/Continuum/"
local paths={}
for _,file in ipairs({"RollThrough","SplitPress","ReserveLift"}) do
 table.insert(paths,base.."plates/"..file..".mp4")
end
mp:ImportMedia(paths)
local m=bin()
put(m["Video.mp4"],0,252,1,480,true)
tl:AddTrack("video")
tl:SetTrackName("video",1,"Performance • source")
tl:SetTrackName("video",2,"World Shift • Continuum")
local shots={
 {"Booth","Codex",0,31,0},{"Post","Codex",31,29,31},
 {"Roll","RollThrough",60,53,0},{"Time","IceTime",113,39,0},
 {"Press","SplitPress",152,28,0},{"Gate","SplitPress",180,18,28},
 {"Reserve","ReserveLift",198,40,0},{"Return","ReserveLift",238,14,40}
}
for j,shot in ipairs(shots) do
 local n=shot[1]
 local it=put(m[shot[2]..".mp4"],shot[3],shot[4],2,shot[5])
 tl:AddMarker(shot[3],"Orange",n,"",1)
 it:SetClipColor(j%2==1 and "Teal" or "Apricot")
 if n=="Gate" then
  local c=it:AddFusionComp()
  local o=c:AddTool("Transform",1,1)
  o:SetAttrs({TOOLS_Name="GatePush"})
  o:ConnectInput("Input",c:FindTool("MediaIn1").Output)
  o.Size:SetExpression("1+.042*sin(3.14159265*(time-comp.RenderStart)/17)^2")
  local out=c:FindTool("MediaOut1")
  out:ConnectInput("Input",o.Output)
  out:ConnectInput("Input",c:FindTool("MediaIn1").Output)
  out:ConnectInput("Input",o.Output)
  it:ExportFusionComp(base.."src/GatePush.comp",1)
 end
end
tl:SetCurrentTimecode("01:00:00:00")
assert(tl:GetEndFrame()==z+252)
pm:SaveProject()
assert(p:SetCurrentRenderFormatAndCodec("mp4","H264"))
assert(p:SetRenderSettings({TargetDir=root.."renders",CustomName="Continuum",ExportVideo=true,ExportAudio=false,SelectAllFrames=false,MarkIn=z,MarkOut=z+251,FormatWidth=1080,FormatHeight=1920}))
local id=assert(p:AddRenderJob())
assert(p:StartRendering(id))
