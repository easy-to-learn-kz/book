if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Graph-11";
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

import flowchart;
usepackage("babel", "russian");
usepackage("fontenc", "T2A");
unitsize(1cm);
path circ=circle((0,0), 0.15);

draw((3,4)--(3,0)--(0,0)--(0,4.75));
draw((0,5.25)--(0,6)--(8,6)--(8,2)--(5.75,2));
draw((0,2)--(5.25,2));
draw((0,4)--(8,4));
draw((5,4)--(5,6));
draw((-0.15,4.75)--(0.15,4.75));
draw((-0.15,5.25)--(0.15,5.25));
draw((5.25,1.85)--(5.25,2.15));
draw((5.75,1.85)--(5.75,2.15));
draw((-1,5)--(1.5,5)--(1.5,5.5)--(-0.5,5.5)--(-0.5,6.5)--(4.5,6.5)--(4.5,5.5)--(5.5,5.5)--(5.5,6.5)--(8.5,6.5)--(8.5,4.5)--(7.5,4.5)--(7.5,3.5)--(3.5,3.5)--(3.5,4.5)--(2.5,4.5)--(2.5,3.5)--(-0.5,3.5)--(-0.5,0.5)--(0.5,0.5)--(0.5,-0.5)--(3.5,-0.5)--(3.5,0.5)--(2.5,0.5)--(2.5,3)--(8.5,3)--(8.5,1.5)--(7.5,1.5)--(7.5,2.5)--(5.5,2.5)--(5.5,1));
draw((-1.5,3.5)--(-1.5,4.5), arrow=ArcArrow(SimpleHead));
draw((7,0.5)--(6,0.5), arrow=ArcArrow(SimpleHead));

fill(shift((0,5.5))*circ, blue);
fill(shift((4.5,6))*circ, blue);
fill(shift((5,5.5))*circ, blue);
fill(shift((5.5,6))*circ, blue);
fill(shift((8,4.5))*circ, blue);
fill(shift((7.5,4))*circ, blue);
fill(shift((3.5,4))*circ, blue);
fill(shift((2.5,4))*circ, blue);
fill(shift((0,3.5))*circ, blue);
fill(shift((0,0.5))*circ, blue);
fill(shift((0.5,0))*circ, blue);
fill(shift((3,0.5))*circ, blue);
fill(shift((2.5,2))*circ, blue);
fill(shift((3,3))*circ, blue);
fill(shift((8,3))*circ, blue);
fill(shift((7.5,2))*circ, blue);

label(graphic("Graph-3.png", "width=1cm"), (-1.5, 5));
label(graphic("Graph-3.png", "width=1cm"), (5.5, 0.5));
add(pack(Label("Bully", fontsize(8)), Label("Arnur", fontsize(8))), (-1.5,3.25));
add(pack(Label("Bully Arnur", fontsize(8)), Label("from the future", fontsize(8))), (8,0.75));
