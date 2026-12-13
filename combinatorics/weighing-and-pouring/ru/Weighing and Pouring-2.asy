if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Weighing and Pouring-2";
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

unitsize(0.75cm);
pair A1=(0,4), A2=(3,1), A3=(4,0), A4=(4,4), A5=(6,2), A6=(8,0), A7=(8,4), A8=(9,3), A9=(12,0);

coordinates(-1,14,-1,6);
draw((-1,4)--(14,4), dashed);
draw((3,-1)--(3,6), linewidth(1bp));
draw((6,-1)--(6,6), linewidth(1bp));
draw((9,-1)--(9,6), linewidth(1bp));
draw((12,-1)--(12,6), linewidth(1bp));
draw(A1--A2, linewidth(0.75bp), Arrow(size=5));
draw(A2--A3, linewidth(0.75bp), Arrow(size=5));
draw(A3--A4, linewidth(0.75bp), Arrow(size=5));
draw(A4--A5, linewidth(0.75bp), Arrow(size=5));
draw(A5--A6, linewidth(0.75bp), Arrow(size=5));
draw(A6--A7, linewidth(0.75bp), Arrow(size=5));
draw(A7--A8, linewidth(0.75bp), Arrow(size=5));
draw(A8--A9, linewidth(0.75bp), Arrow(size=5));

dot(A1);
dot(A2);
dot(A3);
dot(A4);
dot(A5);
dot(A6);
dot(A7);
dot(A8);
dot(A9);

label("\(4\)", (0,4), dir(135));
label("\(3\)", (0,3), dir(135));
label("\(2\)", (0,2), dir(135));
label("\(1\)", (0,1), dir(135));
label("\(3\)", (A2.x,0), dir(-45));
label("\(3\)", (A5.x,0), dir(-45));
label("\(3\)", (A8.x,0), dir(-45));
label("\(3\)", (A9.x,0), dir(-45));
label("\(1\)", A3, dir(-45));
label("\(2\)", A6, dir(-45));
