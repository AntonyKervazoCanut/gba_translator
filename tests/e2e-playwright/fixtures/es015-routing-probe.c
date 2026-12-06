/* Mire RAM : consommateurs ROM, expansion FD et impression natives.
 * Les pages sont présentées en lignes séparées ; ce n'est pas un parcours de jeu. */
#ifndef PROBE_BUFFER_LENGTH
#define PROBE_BUFFER_LENGTH 5
#endif
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
void run(void) {
    *(volatile u16 *)0x4000208 = 0;
    *(volatile u16 *)0x4000000 = 0x403;
    volatile u32 *params = (u32 *)0x202f000;
    volatile u32 *result = (u32 *)0x202e000;
    volatile u8 *window = (u8 *)0x20204b4;
    volatile u8 *tiles = (u8 *)0x2038000;
    volatile u8 *name = (u8 *)0x202f200;
    for (int i=0;i<7;i++) name[i]=0xc7; /* MMMMMMM : fixture uniquement. */
    name[7]=0xff;
    /* FD02 : cinq glyphes par défaut (ES-016), trois pour les pronoms ES-018. */
#ifndef PROBE_FIXED_WINDOW
    for (int i=0;i<PROBE_BUFFER_LENGTH;i++) ((volatile u8 *)0x2021cd0)[i]=0xc7;
    ((volatile u8 *)0x2021cd0)[PROBE_BUFFER_LENGTH]=0xff;
#endif
#ifdef PROBE_SECOND_BUFFER
    for (int i=0;i<PROBE_BUFFER_LENGTH;i++) ((volatile u8 *)0x2021cf0)[i]=0xc7;
    ((volatile u8 *)0x2021cf0)[PROBE_BUFFER_LENGTH]=0xff;
#endif
    *(volatile u32 *)0x300500c=(u32)name;
#ifdef PROBE_RIVAL
    /* FD06 : SaveBlock1 + 0x3a4c, sans sauvegarde sur disque. */
    *(volatile u32 *)0x3005008=0x2010000;
    for (int i=0;i<7;i++) ((volatile u8 *)0x2013a4c)[i]=0xc7;
    ((volatile u8 *)0x2013a4c)[7]=0xff;
#endif
    u8 *text=(u8 *)0x202a000;
    u8 *line=(u8 *)0x202a400;
    volatile u8 *ref=(u8 *)params[0];
    u32 target=ref[0]|(ref[1]<<8)|(ref[2]<<16)|(ref[3]<<24);
    if (params[2]) {
        /* Mire ES-021 : sept M par tampon, jamais un contexte de combat simulé.
         * Les commandes originales sont lues et vérifiées séparément en ROM. */
        volatile u8 *source=(u8 *)target;
        int out=0;
        for(int i=0;i<512 && out<500;i++) {
            int value=source[i];
            if(value==0xfd) {i++;for(int j=0;j<7;j++)text[out++]=0xc7;}
            else {text[out++]=value;if(value==0xff)break;}
        }
        text[out]=0xff;
    } else ((u8 *(*)(u8 *,u32))0x8008fcd)(text,target);
#ifdef PROBE_FIXED_WINDOW
    if (params[7]) {
        /* La commande callnative de la tablette transforme les FE après le
         * premier en FA. Extraire deux lignes visibles du tampon du script. */
        *(volatile u32 *)0x3000f14=target;
        ((void (*)(void))0x9ec285d)();
        volatile u8 *pages=(u8 *)0x2022c64;
        int line_number=0, out=0;
        for(int i=0;i<512;i++) {
            u8 value=pages[i];
            if (value==0xff) break;
            if (value==0xfe || value==0xfa) {
                if (line_number==params[7]-1) text[out++]=0xfe;
                line_number++;
            } else if (line_number==params[7]-1 || line_number==params[7]) {
                text[out++]=value;
            }
        }
        text[out]=0xff;
    }
#endif
    for(int i=0;i<19200;i++)tiles[i]=0;
    for(int i=0;i<12;i++)window[i]=0;
    window[3]=30; window[4]=20;
#ifdef PROBE_FIXED_WINDOW
    window[3]=params[3]; window[4]=params[4];
#endif
    *(volatile u32 *)(window+8)=(u32)tiles;
    ((void (*)(u32))0x8002c1d)(0x841f444);
    volatile u8 *colors=(u8 *)0x202f100;
    colors[0]=0; colors[1]=1; colors[2]=2;
    int count=0,length=0;
    for(int i=0;i<512;i++) {
        int value=text[i];
        if(value==0xfe || value==0xfa || value==0xfb || value==0xff) {
            line[length]=0xff;
            int width=((int (*)(int,u32,int))0x8005ed5)(params[1],(u32)line,0);
            result[4+count]=width;
#ifndef PROBE_FIXED_WINDOW
            if(count<7) ((void (*)(int,int,int,int,u32,int,u32))0x812e51d)
                (0,params[1],4,4+20*count,(u32)colors,255,(u32)line);
#endif
            count++; length=0;
            if(value==0xff)break;
        } else {
            line[length++]=value;
            if(value==0xfc) {line[length++]=text[++i];line[length++]=text[++i];}
            else if(value==0xf8 || value==0xf9)line[length++]=text[++i];
        }
    }
#ifdef PROBE_FIXED_WINDOW
    /* Un seul appel sur le bloc entier. Les retours FE traversent l'imprimeur. */
    ((void (*)(int,int,int,int,u32,int,u32))0x812e51d)
        (0,params[1],params[5],params[6],(u32)colors,255,(u32)text);
#endif
    volatile u16 *screen=(u16 *)0x6000000;
    for(int y=0;y<160;y++)for(int x=0;x<240;x++) {
        int tile=(y/8)*window[3]+x/8;
#ifdef PROBE_FIXED_WINDOW
        if(x>=8*window[3] || y>=8*window[4]) {
            screen[y*240+x]=0x6318;
            continue;
        }
#endif
        int byte=tiles[tile*32+(y%8)*4+(x%8)/2];
        int pixel=(byte>>((x%2)*4))&15;
        screen[y*240+x]=pixel==0?0x7fff:pixel==2?0x4210:0;
    }
    result[0]=0x1043;result[1]=target;result[2]=count;
    for(;;){}
}
