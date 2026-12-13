if(!settings.multipleView) settings.batchView=false;
settings.tex="pdflatex";
defaultfilename="Grid Coloring-20";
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

size(3cm);
int n=5;
pair A=dir(210), B=dir(90), C=dir(-30);

for (int i=0; i<n; ++i){
for (int j=0; j<n-i; ++j){
path p=(A+i*((B-A)/n)+j*((C-A)/n))--(A+(i+1)*((B-A)/n)+j*((C-A)/n))--(A+i*((B-A)/n)+(j+1)*((C-A)/n))--cycle;

fill(p, gray+opacity(0.5));

draw(p);}}
