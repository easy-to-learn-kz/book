if(!settings.multipleView) settings.batchView=false;
settings.tex="xelatex";
defaultfilename="Grid Coloring-23";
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

unitsize(0.9cm);
path f=(0,0)--(0,2)--(1,2)--(1,1)--(2,1)--(2,2)--(3,2)--(3,1)--(4,1)--(4,0)--cycle, z=(0,0)--(0,1)--(1,1)--(1,2)--(3,2)--(3,1)--(2,1)--(2,0)--cycle;
path[] ff=(0,1)--(1,1)^^(1,1)--(1,0)^^(2,1)--(2,0)^^(2,1)--(3,1)^^(3,1)--(3,0), zz=(1,1)--(1,0)^^(1,1)--(2,1)^^(2,2)--(2,1);

draw(ff);
draw(f, linewidth(2bp));
draw(shift(5,4)*rotate(180)*ff);
draw(shift(5,4)*rotate(180)*f, linewidth(2bp));
draw(shift(2,1)*rotate(90)*zz);
draw(shift(2,1)*rotate(90)*z, linewidth(2bp));
draw(shift(5,0)*rotate(90)*zz);
draw(shift(5,0)*rotate(90)*z, linewidth(2bp));
