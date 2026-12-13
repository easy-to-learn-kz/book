if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Set-3";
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

unitsize(0.4cm);
pair A=(-2,0), B=(2,0), C=(1,1);
path wA=circle(A,3), wB=circle(B,3), wC=circle(C,1);
pair[] N={(C+dir(A--C)/3), (4,1), (3,-2)}, T=intersectionpoints(wA,wB), P=intersectionpoints(wA,wC);

fill(arc(A,P[0],P[1])--arc(C,P[1],P[0],direction=CW)--cycle, O+opacity(0.5));
fill(arc(A,T[1],T[0])--arc(B,T[0],T[1],direction=CW)--cycle, V+opacity(0.5));

draw((0,3)--(0,-3)--cycle, invisible);
draw(arc(A,P[0],P[1])--arc(C,P[1],P[0],direction=CW)--cycle);
draw(arc(A,T[1],T[0])--arc(B,T[0],T[1],direction=CW)--cycle);

label("\(29\)", N[0], fontsize(8));
label("\(32\)", N[1], fontsize(8));
label("\(24\)", N[2], fontsize(8));
