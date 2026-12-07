export function sampleGrid(g,x,z){
 const [x0,z0,x1,z1]=g.bounds;if(x<x0||x>x1||z<z0||z>z1)return null;
 const fx=Math.min(g.nx-1.000001,(x-x0)/(x1-x0)*(g.nx-1)),fz=Math.min(g.nz-1.000001,(z-z0)/(z1-z0)*(g.nz-1));
 const ix=Math.floor(fx),iz=Math.floor(fz),u=fx-ix,v=fz-iz,a=iz*g.nx+ix;
 const h0=g.data[a]*g.scale,h1=g.data[a+1]*g.scale,h2=g.data[a+g.nx]*g.scale,h3=g.data[a+g.nx+1]*g.scale;
 if(h0===-9999||h1===-9999||h2===-9999||h3===-9999)return null;
 return u+v<=1?h0+(h1-h0)*u+(h2-h0)*v:h3+(h2-h3)*(1-u)+(h1-h3)*(1-v);
}
