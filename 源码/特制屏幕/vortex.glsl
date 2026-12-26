#version 300 es
precision highp float;
out vec4 pix;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float hash(vec2 q){
 vec3 u=fract(q.xyx*vec3(.1031,.1030,.0973));
 u+=dot(u,u.yzx+33.33);return fract((u.x+u.y)*u.z);
}
float vnoise(vec2 p){
 vec2 i=floor(p),s=fract(p);s=s*s*(3.-s*2.);
 return mix(mix(hash(i),hash(i+vec2(1,0)),s.x),mix(hash(i+vec2(0,1)),hash(i+1.),s.x),s.y);
}
float n(vec2 p){
 float a=.535,r=0.;
 for(int i=0;i<7;i++){
   r+=a*vnoise(p);p=rot(1.3)*p*2.07+17.;a*=.48;
 }
 return r;
}
float height(vec2 p){
 float d=length(p);float a=atan(p.y,p.x);
 vec2 q=rot(d*4.)*p;float b=n(q*7.+vec2(d*4.,d));
 float f=n(q*11.+b*1.3),theta=d*54.+a*3.+f*5.;
 float spiral=sin(theta+3.*b);
 return spiral*.024+sin(theta*2.+4.*b)*.012+f*.177+.065*b+.085*n(p*32.+.8*vec2(f,b));
}
void main(){
 vec2 p=(gl_FragCoord.xy-vec2(1024.,224.))/452.;
 p.y*=1.57;
 float d=length(p),a=atan(p.y,p.x);
 float h=height(p);
 vec3 normal=normalize(vec3(dFdx(h),dFdy(h),.017));
 vec3 R=reflect(vec3(0.,-.56,-.83),normal);
 float glare=pow(max(0.,dot(R,vec3(.35,.05,.936))),11.);
 float halo=pow(max(0.,dot(R,vec3(-.3,.2,.933))),29.);
 float fres=pow(1.-normal.z,2.);
 vec2 q=rot(d*3.)*p;
 float b=n(q*3.5+11.);
 float f=n(q*11.+b*1.42);
 float z0=sin(d*29.+a*2.+f*4.+b*3.);
 float wave=smoothstep(.35,1.,z0);
 float edge=exp(-9.*abs(d-.34));
 float top=clamp(.25+.41*sin(a*2.+.45)+.32*d,0.,1.);
 float sea=.21+.44*wave+.45*b+.31*f+.5*top+.32*edge;
 vec3 col=mix(vec3(.001,.022,.108),vec3(.015,.62,.69),clamp(1.44*b+.59*top+.21*wave-.6,0.,1.))*sea;
 float foam=pow(max(0.,(.36*h*5.+.65*f+.31*b+.14*wave-.43)),4.)*5.;
 col+=vec3(.55,1.,1.)*(foam+.21*edge+.12*wave);
 col*=.62+.45*normal.z+.28*normal.y-.27*normal.x;
 col+=vec3(.54,.88,1.)*(glare*1.25+halo*2.11+.36*fres)*(.15+.72*wave+.53*edge+.4*top);
 col*=smoothstep(.035,.34,d+.053*b+.042*wave);
 col+=vec3(.12,.52,.75)*smoothstep(.95,1.,sin(23.*d+2.*a+3.*f))*.5*edge;
 col*=.68+.32*exp(-.65*d);
 pix=vec4(pow(col,vec3(.87)),1.);
}
