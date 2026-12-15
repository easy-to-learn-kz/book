if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Graph-1";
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
pair[] V={(1,8), (-1,5), (4,5), (-4,3), (0,3), (4,3), (-6,1), (-4,0), (-2,0), (0,0), (3,1), (7,1), (-7,-2), (-5,-2), (-3,-3), (-1,-2), (2,-1), (4,-2), (7,-1)};

draw(V[0]--V[1]);
draw(V[0]--V[2]);
draw(V[1]--V[3]);
draw(V[1]--V[4]);
draw(V[2]--V[5]);
draw(V[3]--V[6]);
draw(V[3]--V[7]);
draw(V[3]--V[8]);
draw(V[4]--V[9]);
draw(V[5]--V[10]);
draw(V[5]--V[11]);
draw(V[6]--V[12]);
draw(V[7]--V[13]);
draw(V[8]--V[14]);
draw(V[9]--V[15]);
draw(V[9]--V[16]);
draw(V[10]--V[17]);
draw(V[11]--V[18]);

for(int i=0; i<V.length; ++i){
vertice(V[i],red,"\("+string(i+1)+"\)");}
