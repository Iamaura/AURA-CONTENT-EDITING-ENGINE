assert(p and p:GetName()=="AURA - Five Studies")
local mp=p:GetMediaPool()
r:OpenPage("edit")
local tl=assert(mp:CreateEmptyTimeline("World Shift • Ice"))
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
local keys={"Signal","Tumble","Time","Press","Archive","Reserve","Booth"}
local marks={0,60,113,155,180,198,239,252}
local paths={}
for _,n in ipairs({"Signal","Tumble","Time","Reserve"}) do table.insert(paths,root.."Cinema/Ice/plates/Ice"..n..".mp4") end
mp:ImportMedia(paths)
local m=bin()
put(m["Video.mp4"],0,252,1,480,true)
tl:AddTrack("video")
tl:SetTrackName("video",2,"Changing worlds")
for j,n in ipairs(keys) do
 local it=put(m["Ice"..n..".mp4"] or m["Cine"..n..".mp4"],marks[j],marks[j+1]-marks[j],2)
 tl:AddMarker(marks[j],"Orange",n,"",1)
 if j==5 or j==7 then
  local c=it:AddFusionComp()
  local o=c:AddTool("Transform",1,1)
  o:SetAttrs({TOOLS_Name="Lens"..n})
  o:ConnectInput("Input",c:FindTool("MediaIn1").Output)
  o.Size:SetExpression(j==5 and "1+.033*sin(3.14159*(time-comp.RenderStart)/18)" or "1+0.38*max(0,1-(time-comp.RenderStart)/9)")
  o.Center:SetExpression(j==5 and "Point(0.5,0.5)" or "Point(0.5+.064*max(0,1-(time-comp.RenderStart)/9),0.5)")
  local out=c:FindTool("MediaOut1")
  out:ConnectInput("Input",o.Output)
  out:ConnectInput("Input",c:FindTool("MediaIn1").Output)
  out:ConnectInput("Input",o.Output)
  it:ExportFusionComp(root.."Cinema/Ice/src/Lens"..n..".comp",1)
 end
end
assert(tl:GetEndFrame()==z+252)
pm:SaveProject()
assert(p:SetCurrentRenderFormatAndCodec("mp4","H264"))
assert(p:SetRenderSettings({TargetDir=root.."renders",CustomName="IceCut",ExportVideo=true,ExportAudio=false,SelectAllFrames=false,MarkIn=z,MarkOut=z+251,FormatWidth=1080,FormatHeight=1920}))
local id=assert(p:AddRenderJob())
assert(p:StartRendering(id))
