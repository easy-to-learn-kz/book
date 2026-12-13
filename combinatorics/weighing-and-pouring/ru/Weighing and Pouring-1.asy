if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Weighing and Pouring-1";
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
unitsize(0.75cm);
defaultpen(0.75bp);
currentcoordsys=cartesiansystem((0,0),(1,0),dir(60));
point O=(0,0), A=(7,0), B=(0,3), C=(5,3), D=(7,1);

for (int i=0; i<7; ++i){
for (int j=0; j<3; ++j){
if(i!=6 || j!=2){
draw(locate((i,j))--locate((i,j+1))--locate((i+1,j))--cycle, linewidth(0.1));}
if(i!=0 && j==0){
label("\(a_{"+string(i)+"}\)", locate((i,j)), dir(-90), fontsize(8pt));}
if(i==0 && j!=0){
label("\(b_{"+string(j)+"}\)", locate((i,j)), dir(150), fontsize(8pt));}
if((i>0 && i<5) && j==2){
label("\(c_{"+string(i)+"}\)", locate((i,j+1)), dir(90), fontsize(8pt));}
if(i==6 && j==2){
label("\(d_{1}\)", locate((i,j)), dir(30), fontsize(8pt));}}}

draw(O--A, Arrow(size=3));
draw(A--locate((4,3)), Arrow(size=3));
draw(locate((4,3))--locate((4,0)), Arrow(size=3));
draw(locate((4,0))--locate((1,3)), Arrow(size=3));
draw(locate((1,3))--locate((1,0)), Arrow(size=3));
draw(locate((1,0))--locate((0,1)), Arrow(size=3));
draw(locate((0,1))--D, Arrow(size=3));
draw(D--C, Arrow(size=3));
draw(C--locate((5,0)), Arrow(size=3));
draw(locate((5,0))--locate((2,3)), Arrow(size=3));
draw(locate((2,3))--locate((2,0)), Arrow(size=3));
draw(locate((2,0))--locate((0,2)), Arrow(size=3));
draw(locate((0,2))--locate((6,2)), Arrow(size=3));
draw(locate((6,2))--locate((6,0)), Arrow(size=3));
draw(locate((6,0))--locate((3,3)), Arrow(size=3));
draw(locate((3,3))--locate((3,0)), Arrow(size=3));
draw(locate((3,0))--B, Arrow(size=3));
draw(B--O, Arrow(size=3));
draw(O--A--D--C--B--cycle, linewidth(1bp));

label("\(O\)", O, dir(-150));
label("\(A\)", A, dir(-30));
label("\(B\)", B, dir(150));
label("\(C\)", C, dir(30));
label("\(D\)", D, dir(0));
