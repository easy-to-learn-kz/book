if(!settings.multipleView) settings.batchView=false;
settings.tex="xelatex";
defaultfilename="Induction-3";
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

import graph3;
unitsize(0.44cm);
currentprojection=perspective(5,10,7);

for(int k=0; k<4; ++k){
for(int i=0; i<4-k; ++i){
for(int j=0; j<4-k; ++j){
draw(surface((i+1,j+1,k)--(i+1,j,k)--(i+1,j,k+1)--(i+1,j+1,k+1)--cycle), white);
draw(surface((i+1,j+1,k)--(i,j+1,k)--(i,j+1,k+1)--(i+1,j+1,k+1)--cycle), white);
draw(surface((i,j,k+1)--(i+1,j,k+1)--(i+1,j+1,k+1)--(i,j+1,k+1)--cycle), white);
draw((i+1,j+1,k)--(i+1,j,k)--(i+1,j,k+1)--(i+1,j+1,k+1)--cycle);
draw((i+1,j+1,k)--(i,j+1,k)--(i,j+1,k+1)--(i+1,j+1,k+1)--cycle);
draw((i,j,k+1)--(i+1,j,k+1)--(i+1,j+1,k+1)--(i,j+1,k+1)--cycle);}}}
for(int i=1; i<5; ++i){
for(int j=0; j<i; ++j){
for(int k=4-i; k<4; ++k){
draw(surface((i+1,j+1,k)--(i+1,j,k)--(i+1,j,k+1)--(i+1,j+1,k+1)--cycle), white);
draw(surface((i+1,j+1,k)--(i,j+1,k)--(i,j+1,k+1)--(i+1,j+1,k+1)--cycle), white);
draw(surface((i,j,k+1)--(i+1,j,k+1)--(i+1,j+1,k+1)--(i,j+1,k+1)--cycle), white);
draw((i+1,j+1,k)--(i+1,j,k)--(i+1,j,k+1)--(i+1,j+1,k+1)--cycle);
draw((i+1,j+1,k)--(i,j+1,k)--(i,j+1,k+1)--(i+1,j+1,k+1)--cycle);
draw((i,j,k+1)--(i+1,j,k+1)--(i+1,j+1,k+1)--(i,j+1,k+1)--cycle);}}}
