if(!settings.multipleView) settings.batchView=false;
settings.tex="xelatex";
defaultfilename="polynomials-1";
if(settings.render < 0) settings.render=4;
settings.outformat="";
settings.inlineimage=true;
settings.embed=true;
settings.toolbar=false;
viewportmargin=(2,2);

settings.tex="pdflatex";
settings.prc=false;
settings.render=0;
texpreamble("\ifx\XeTeXversion\undefined\ifx\directlua\undefined\usepackage[T2A]{fontenc}\usepackage[utf8]{inputenc}\fi\fi");
defaultpen(miterjoin);
pen V=rgb(54,60,124), O=rgb(238,123,96);
cyan=rgb(0.64,0.66,0.80); // v2: chapters use cyan for shaded cells; now a V tint (with cell opacity 0.5 ~ 20% V)

void cell(pair P, pen p=invisible, string s="", real f=0, int size=1, real l=0.5bp){
fill(shift(P)*scale(size)*unitsquare, p+opacity(0.5));

for(int i=0; i<size; ++i){
for(int j=0; j<size; ++j){
draw(shift(P+(i,j))*unitsquare, linewidth(0.1bp));}}
draw(shift(P)*scale(size)*unitsquare, linewidth(l));

label(s, P+(size/2,size/2), fontsize(f));}

void coordinates(int x1, int x2, int y1, int y2){
for(int i=x1+1; i<x2; ++i){
draw((i,y1)--(i,y2), linewidth(0.1bp));}
for(int i=y1+1; i<y2; ++i){
draw((x1,i)--(x2,i), linewidth(0.1bp));}
draw((x1,0)--(x2,0), linewidth(0.75bp), arrow=Arrow);
draw((0,y1)--(0,y2), linewidth(0.75bp), arrow=Arrow);

dot("\(O\)", (0,0), SW);

label("\(x\)", (x2,0), S);
label("\(y\)", (0,y2), W);}

void vertice(pair O, pen p=black, pen q=white, string s=""){
dot(O, filltype=FillDraw(fillpen=q), 5/3*linewidth(defaultpen)+p);

label(s, O, fontsize(16/3*linewidth(defaultpen)));}

import graph;
size(0.6*13cm, 0.37*13cm, IgnoreAspect);
real[] c={sqrt(1/2), sqrt(3/2), sqrt(5/2), sqrt(7/2), sqrt(9/2)};
real L(int n, real x){
if(n==0) return 1; if(n==1) return x;
if(n==2) return (3x^2-1)/2; if(n==3) return (5x^3-3x)/2;
return (35x^4-30x^2+3)/8;
}
pen[] col={V, O, rgb(0.85,0.65,0.13), rgb(0.2,0.6,0.3), rgb(0.55,0.25,0.55)};
int[] ord={0,2,4,1,3};
for(int i=0; i<5; ++i){
int n=ord[i];
real f(real x){ return c[n]*L(n,x); }
path g=graph(f, -1, 1, 200);
fill((-1,0)--g--(1,0)--cycle, col[i]+opacity(0.18));
draw(g, col[i]+0.9bp);
}
xaxis(Ticks(Label(fontsize(8pt)), Ticks=new real[]{-1,-0.5,0.5,1}, Size=2));
yaxis(Ticks(Label(fontsize(8pt)), Ticks=new real[]{-1,1,2}, Size=2));
