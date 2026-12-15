if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Graph-2";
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

size(6cm);
defaultpen(1.5bp);
pair[] V={(-5,6.5), (4.25,6), (4,0.1), (-5.25,-0.3), (-0.15,-4.85)};

draw(V[0]--V[1], yellow*0.8);
draw(V[1]--V[2], yellow*0.8);
draw(V[1]--V[3], yellow*0.8);
draw(V[2]--V[3], yellow*0.8);
draw(V[2]--V[4], yellow*0.8);
draw(V[3]--V[4], yellow*0.8);

for(pair P:V){
vertice(P);}

label("\(a\)", V[0]--V[1]);
label("\(b\)", V[1]--V[2]);
label("\(c\)", V[1]--V[3]);
label("\(d\)", V[2]--V[3]);
label("\(e\)", V[2]--V[4]);
label("\(f\)", V[3]--V[4]);
