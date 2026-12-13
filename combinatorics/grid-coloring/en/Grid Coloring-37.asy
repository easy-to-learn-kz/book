if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Grid Coloring-37";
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

unitsize(0.5cm);
cell(0,0,gray);
cell(1,0);
cell(1,1,gray);
cell(0,1);
cell(0,2,gray);
cell(1,2);
cell(1,3,gray);
cell(0,3);
cell(2,2,gray);
cell(3,2);
cell(3,3,gray);
cell(2,3);

fill(circle((1.5,0.5),1/4), black);
fill(circle((1.5,2.5),1/4), black);
fill(circle((3.5,2.5),1/4), black);
