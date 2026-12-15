if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Combinatorial Geometry-7";
if(settings.render < 0) settings.render=4;
settings.outformat="";
settings.inlineimage=true;
settings.embed=true;
settings.toolbar=false;
viewportmargin=(2,2);

defaultpen(miterjoin);
pen V=rgb(54,60,124), O=rgb(238,123,96);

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

import geometry;
unitsize(1cm);
path p=(-1,-1)--(-1,1)--(0,1)--(0,0)--(1,0)--(1,-1)--cycle;

filldraw(p, gray+opacity(0.5), linewidth(2bp));

draw(point(p,1)--point(p,2), StickIntervalMarker(1,1,5,linewidth(1bp)));
draw(point(p,2)--point(p,3), StickIntervalMarker(1,1,5,linewidth(1bp)));
draw(point(p,3)--point(p,4), StickIntervalMarker(1,1,5,linewidth(1bp)));
draw(point(p,4)--point(p,5), StickIntervalMarker(1,1,5,linewidth(1bp)));

markrightangle(point(p,6), point(p,1), point(p,2), size=5);
markrightangle(point(p,1), point(p,2), point(p,3), size=5);
markrightangle(point(p,2), point(p,3), point(p,4), size=5);
markrightangle(point(p,5), point(p,4), point(p,3), size=5);
markrightangle(point(p,4), point(p,5), point(p,6), size=5);
markrightangle(point(p,5), point(p,6), point(p,1), size=5);
