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
if(typeof module!=="undefined") module.exports={locate,measure,compatible};
