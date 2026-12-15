if(!settings.multipleView) settings.batchView=false;
settings.tex="xelatex";
defaultfilename="Counting-4";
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

size(11cm);
defaultpen(1.5bp);
pair A=(0,0), B=(4,0), C=(8,0), a=(2,1), c=(2,-1), C1=(6,2), C2=(6,1), C4=(6,-1), C5=(6,-2);

draw(A..a..B, blue);
draw(A--B, blue);
draw(A..c..B, blue);
draw(B..C1..C, red);
draw(B..C2..C, red);
draw(B--C, red);
draw(B..C4..C, red);
draw(B..C5..C, red);

vertice(A);
vertice(B);
vertice(C);

label("\(A\)", A, 2*dir(-90), fontsize(16pt));
label("\(B\)", B, 3*dir(-110), fontsize(16pt));
label("\(C\)", C, 2*dir(-60), fontsize(16pt));
label("\(a\)", B..a..A, fontsize(16pt));
label("\(b\)", B--A, fontsize(16pt));
label("\(c\)", B..c..A, fontsize(16pt));
label("\(1\)", C..C1..B, fontsize(16pt));
label("\(2\)", C..C2..B, fontsize(16pt));
label("\(3\)", C--B, fontsize(16pt));
label("\(4\)", C..C4..B, fontsize(16pt));
label("\(5\)", C..C5..B, fontsize(16pt));
