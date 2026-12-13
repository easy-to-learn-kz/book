if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Pigeonhole Principle-1";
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

size(4cm);

for(int i=0; i<7; ++i){
for(int j=0; j<7; ++j){
cell(i,j);}}
cell((0,0),gray);
cell((2,0),gray);
cell((4,0),gray);
cell((6,0),gray);
cell((0,2),gray);
cell((1,2),gray);
cell((5,2),gray);
cell((6,2),gray);
cell((0,4),gray);
cell((1,4),gray);
cell((2,4),gray);
cell((3,4),gray);
cell((5,4),gray);
cell((6,4),gray);
cell((0,6),gray);
cell((1,6),gray);
cell((2,6),gray);
cell((4,6),gray);
cell((5,6),gray);
cell((6,6),gray);
