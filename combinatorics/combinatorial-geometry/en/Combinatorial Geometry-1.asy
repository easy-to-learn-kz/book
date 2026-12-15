if(!settings.multipleView) settings.batchView=false;
settings.tex="xelatex";
defaultfilename="Combinatorial Geometry-1";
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

size(9cm);
defaultpen(1.5bp);
pair[] V;
for(int i=0; i<16; ++i){
V[i]=dir(90+360/16*i);}

draw(V[0]--V[1]);
draw(V[0]--V[2]);
draw(V[0]--V[3], blue);
draw(V[0]--V[4]);
draw(V[0]--V[5]);
draw(V[0]--V[6], blue);
draw(V[0]--V[7], red);
draw(V[0]--V[8], blue);
draw(V[0]--V[9]);
draw(V[0]--V[10], red);
draw(V[0]--V[11], red);
draw(V[0]--V[12], red);
draw(V[0]--V[13], blue);
draw(V[0]--V[14], blue);
draw(V[0]--V[15], red);

draw(V[1]--V[2], blue);
draw(V[1]--V[3], blue);
draw(V[1]--V[4], red);
draw(V[1]--V[5], blue);
draw(V[1]--V[6], blue);
draw(V[1]--V[7], red);
draw(V[1]--V[8]);
draw(V[1]--V[9], red);
draw(V[1]--V[10], blue);
draw(V[1]--V[11]);
draw(V[1]--V[12]);
draw(V[1]--V[13]);
draw(V[1]--V[14], red);
draw(V[1]--V[15], red);

draw(V[2]--V[3], red);
draw(V[2]--V[4], red);
draw(V[2]--V[5], red);
draw(V[2]--V[6]);
draw(V[2]--V[7], red);
draw(V[2]--V[8]);
draw(V[2]--V[9], blue);
draw(V[2]--V[10]);
draw(V[2]--V[11], red);
draw(V[2]--V[12], blue);
draw(V[2]--V[13], blue);
draw(V[2]--V[14], blue);
draw(V[2]--V[15]);

draw(V[3]--V[4]);
draw(V[3]--V[5]);
draw(V[3]--V[6]);
draw(V[3]--V[7], blue);
draw(V[3]--V[8]);
draw(V[3]--V[9], blue);
draw(V[3]--V[10], red);
draw(V[3]--V[11], blue);
draw(V[3]--V[12]);
draw(V[3]--V[13], red);
draw(V[3]--V[14], red);
draw(V[3]--V[15], red);

draw(V[4]--V[5], blue);
draw(V[4]--V[6], blue);
draw(V[4]--V[7], blue);
draw(V[4]--V[8], red);
draw(V[4]--V[9], blue);
draw(V[4]--V[10], red);
draw(V[4]--V[11]);
draw(V[4]--V[12], red);
draw(V[4]--V[13], blue);
draw(V[4]--V[14]);
draw(V[4]--V[15]);

draw(V[5]--V[6], red);
draw(V[5]--V[7]);
draw(V[5]--V[8], blue);
draw(V[5]--V[9], red);
draw(V[5]--V[10]);
draw(V[5]--V[11], blue);
draw(V[5]--V[12], red);
draw(V[5]--V[13]);
draw(V[5]--V[14], blue);
draw(V[5]--V[15], red);

draw(V[6]--V[7], red);
draw(V[6]--V[8], red);
draw(V[6]--V[9]);
draw(V[6]--V[10], red);
draw(V[6]--V[11]);
draw(V[6]--V[12], blue);
draw(V[6]--V[13]);
draw(V[6]--V[14], red);
draw(V[6]--V[15], blue);

draw(V[7]--V[8]);
draw(V[7]--V[9]);
draw(V[7]--V[10], blue);
draw(V[7]--V[11]);
draw(V[7]--V[12], blue);
draw(V[7]--V[13], red);
draw(V[7]--V[14], blue);
draw(V[7]--V[15]);

draw(V[8]--V[9], blue);
draw(V[8]--V[10], blue);
draw(V[8]--V[11], red);
draw(V[8]--V[12], blue);
draw(V[8]--V[13], red);
draw(V[8]--V[14]);
draw(V[8]--V[15], red);

draw(V[9]--V[10], red);
draw(V[9]--V[11], red);
draw(V[9]--V[12]);
draw(V[9]--V[13], red);
draw(V[9]--V[14]);
draw(V[9]--V[15], blue);

draw(V[10]--V[11]);
draw(V[10]--V[12]);
draw(V[10]--V[13], blue);
draw(V[10]--V[14]);
draw(V[10]--V[15], blue);

draw(V[11]--V[12], blue);
draw(V[11]--V[13], blue);
draw(V[11]--V[14], red);
draw(V[11]--V[15], blue);

draw(V[12]--V[13], red);
draw(V[12]--V[14], red);
draw(V[12]--V[15]);

draw(V[13]--V[14]);
draw(V[13]--V[15]);

draw(V[14]--V[15], blue);

for(pair O:V){
vertice(O, black, lightblue);}
