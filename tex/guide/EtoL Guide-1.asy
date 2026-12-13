if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="EtoL Guide-1";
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
size(6cm);
point O1=14/(cos(radians(18))-cos(radians(162)))*dir(18), O2=14/(cos(radians(18))-cos(radians(162)))*dir(90), O3=14/(cos(radians(18))-cos(radians(162)))*dir(162), O4=14/(cos(radians(18))-cos(radians(162)))*dir(-126), O5=14/(cos(radians(18))-cos(radians(162)))*dir(-54), O6=1/2*O1, O7=1/2*O2, O8=1/2*O3, O9=1/2*O4, O10=1/2*O5;
circle w1=circle(O1,0.5), w2=circle(O2,0.5), w3=circle(O3,0.5), w4=circle(O4,0.5), w5=circle(O5,0.5), w6=circle(O6,0.5), w7=circle(O7,0.5), w8=circle(O8,0.5), w9=circle(O9,0.5), w10=circle(O10,0.5);

draw(O1--O2--O3--O4--O5--cycle, linewidth(1.5));
draw(O6--O8--O10--O7--O9--cycle, linewidth(1.5));
draw(O1--O6, linewidth(1.5));
draw(O2--O7, linewidth(1.5));
draw(O3--O8, linewidth(1.5));
draw(O4--O9, linewidth(1.5));
draw(O5--O10, linewidth(1.5));
draw(w1, linewidth(3));
draw(w2, linewidth(3));
draw(w3, linewidth(3));
draw(w4, linewidth(3));
draw(w5, linewidth(3));
draw(w6, linewidth(3));
draw(w7, linewidth(3));
draw(w8, linewidth(3));
draw(w9, linewidth(3));
draw(w10, linewidth(3));

fill(w1, blue);
fill(w2, blue);
fill(w3, blue);
fill(w4, blue);
fill(w5, blue);
fill(w6, blue);
fill(w7, blue);
fill(w8, blue);
fill(w9, blue);
fill(w10, blue);
