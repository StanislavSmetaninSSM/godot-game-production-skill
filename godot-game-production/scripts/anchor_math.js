"use strict";
function locate(x,y,rect) {
  const u=(x-rect.left)/rect.width, v=(y-rect.top)/rect.height;
  if(!(rect.width>0 && rect.height>0 && u>=0 && u<=1 && v>=0 && v<=1)) throw RangeError("Outside image");
  return [u,v];
}
function compatible(w,h,W,H) {
  return [w,h,W,H].every(x=>Number.isSafeInteger(x)&&x>0) && w*H===W*h;
}
function measure(a,b,w,h) {
  if(a.length!==2 || b.length!==2 || !compatible(w,h,w,h) || ![...a,...b].every(n=>Number.isFinite(n)&&n>=0&&n<=1)) throw RangeError("Invalid anchor");
  const dx=b[0]-a[0], dy=b[1]-a[1];
  return [dx*100,dy*100,dx*w,dy*h];
}
function record(points,ref,render) {
  const valid=f=>f && typeof f.hash==='string' && /^[a-f0-9]{64}$/.test(f.hash)
  if(!valid(ref)||!valid(render)||!compatible(ref.w,ref.h,render.w,render.h)||
    !Array.isArray(points)||!points.length||points.length>256)throw Error("Проверьте кадры и количество точек")
  const seen=new Set()
  const rows=points.map(({name,a,b})=>{
    if(typeof name!=='string'||!name.trim()||name.length>80||seen.has(name.trim())||
       !Array.isArray(a)||!Array.isArray(b))throw Error("Проверьте имена и координаты")
    seen.add(name.trim())
    return {name:name.trim(),a:[...a],b:[...b],delta:measure(a,b,render.w,render.h)}
  })
  return {version:1,ref,render,points:rows}
}
function load(text,ref,render) {
  const saved=JSON.parse(text)
  const same=(a,b)=>a.hash===b.hash&&a.w===b.w&&a.h===b.h
  if(saved.version!==1||!same(ref,saved.ref)||!same(render,saved.render))
    throw Error("Файл относится к другой паре кадров")
  return record(saved.points,ref,render).points
}
if(typeof module!=="undefined") module.exports={locate,measure,compatible,record,load};
