if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Algebraic Identities and Factorials-2";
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

unitsize(1cm);

for(int i=0; i<5; ++i){
draw(shift(0,i)*scale(5-i)*unitsquare);}
draw(brace((-0.1,0),(-0.1,5)));

label("\(1\)", (0,5)--(1,5), N);
label("\(1\)", ((0,4)+(1,5))/2);
label("\(2\)", (1,5)--(2,5), N);
label("\(3\)", ((1,3)+(2,4))/2);
label("\(3\)", (2,5)--(3,5), N);
label("\(5\)", ((2,2)+(3,3))/2);
label("\(\ldots\)", (3,5)--(4,5), N);
label("\(\ldots\)", ((3,1)+(4,2))/2);
label("\(n\)", (4,5)--(5,5), N);
label("\(2n-1\)", ((3.75,0)+(4.75,1))/2);
label("\(n\)", (-1.1,2.5));
label("\(n\)", (6.1,2.5), invisible);
