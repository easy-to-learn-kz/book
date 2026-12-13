if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Grid Coloring-38";
if(settings.render < 0) settings.render=4;
settings.outformat="";
settings.inlineimage=true;
settings.embed=true;
settings.toolbar=false;
viewportmargin=(2,2);

void cell(real x, real y, pen p=invisible, string s="", real f=0, int r=1, real l=0.5bp){
fill((x,y)--(x+r,y)--(x+r,y+r)--(x,y+r)--cycle, p+opacity(0.5));

for(int i=0; i<r; ++i){
for(int j=0; j<r; ++j){
draw((x+i,y+j)--(x+i+1,y+j)--(x+i+1,y+j+1)--(x+i,y+j+1)--cycle);}}
draw((x,y)--(x+r,y)--(x+r,y+r)--(x,y+r)--cycle, linewidth(l));

label(s, (x+r/2,y+r/2), fontsize(f));}

void UL(real x, real y){
cell(2*x,2*y,gray);
cell(2*x+1,2*y);
cell(2*x+1,2*y+1,gray);
cell(2*x,2*y+1);

fill(circle((2*x+0.5,2*y+1.5),1/4), black);}
void LR(real x, real y){
cell(2*x,2*y,gray);
cell(2*x+1,2*y);
cell(2*x+1,2*y+1,gray);
cell(2*x,2*y+1);

fill(circle((2*x+1.5,2*y+0.5),1/4), black);}
unitsize(0.5cm);
LR(0,0);
LR(1,0);
LR(2,0);
LR(3,0);
LR(4,0);
LR(5,0);
LR(6,0);
UL(0,1);
UL(1,1);
UL(2,1);
UL(3,1);
LR(4,1);
LR(5,1);
LR(6,1);
UL(0,2);
UL(1,2);
UL(2,2);
UL(3,2);
LR(4,2);
LR(5,2);
LR(6,2);
UL(0,3);
UL(1,3);
UL(2,3);
UL(3,3);
UL(4,3);
UL(5,3);
LR(6,3);

draw((0,0)--(0,2)--(8,2)--(8,6)--(12,6)--(12,8)--(14,8), linewidth(1.5));
