if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Grid Coloring-24";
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

unitsize(1cm);
for(int i=0; i<3; ++i){
for(int j=0; j<4; ++j){
draw((i,j)--(i+1,j)--(i+1,j+1)--(i,j+1)--cycle, linewidth(0.1));}}
draw((1,0)--(1,1)--(2,1)--(2,2)--(1,2)--(1,3)--(2,3)--(2,4), linewidth(2));
draw((0,0)--(0,4)--(3,4)--(3,0)--cycle, linewidth(2));
