if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Grid Coloring-13";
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

unitsize(0.25cm);
for(int i=0; i<10; ++i){
for(int j=0; j<10; ++j){
if(i%2==0 && j%2==0){
cell(i,j,blue,"\(1\)",6);}
if(i%2==0 && j%2==1){
cell(i,j,red,"\(2\)",6);}
if(i%2==1 && j%2==1){
cell(i,j,green,"\(3\)",6);}
if(i%2==1 && j%2==0){
cell(i,j,yellow,"\(4\)",6);}}}
