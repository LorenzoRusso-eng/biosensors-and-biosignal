
snew=[];TRIG=[];
for
j=1:size(dat,3)
snew=[snew;squeeze(dat(:,:,j))'];
TRIG=[TRIG;[1;zeros(size(dat,2)-1,1)]];
end
time=(0:size(dat,2)-1)/Fs;
hh.TRIG=(find(TRIG==1));
hh.SampleRate=Fs;
hh.Classlabel=ones(size(dat,3),1);

maps=calcErdsMap(double(snew), hh, [0 0 time(end)], [5 30],'sig','boot','ref',[0
 2]);
for
chn = 1:length(maps.ERDS)
sig_matrix = (maps.ERDS{chn}.cl > 0 & maps.ERDS{chn}.cu > 0) |
...
(maps.ERDS{chn}.cl < 0 & maps.ERDS{chn}.cu < 0);
maps.ERDS{chn}.erds = sig_matrix .* maps.ERDS{chn}.erds;
end;
counter_plots = 1; 
% Iterates through all subplots
for
i_rows = 1:size(maps.ERDS,1)
for
i_cols = 1:size(maps.ERDS,2)
ma(counter_plots)=max(maps.ERDS{counter_plots}.erds(:));
mi(counter_plots)=min(maps.ERDS{counter_plots}.erds(:));
counter_plots=counter_plots+1;
end
end
maa=max(abs([ma(:);mi(:)]));
Ntrials=size(dat,3);


indsf=[1:1:25 27 29 32:34 37:39];
figure;
for
j=1:33
subtightplot (8, 5, indsf(j), [0.05 0.03], [0.05 0.05], [0.03 0.03]);
imagesc(maps.t_plot-3,maps.f_plot,100*maps.ERDS{j}.erds')
load erdscolormap;
colormap(erdcolormap);
set(gca,'YDir','normal')
% temp=squeeze(MA(:,:,:));
% temp
set(gca, 'clim', [-120 120]);
% set(gca, 'clim', [-maa maa]*100);
ylabel('Hz')
xlabel('s')
title(sprintf('%s',labels{j}),'FontWeight','bold')
yl=ylim;
xl=xlim;
hold on;plot(zeros(1,length(yl(1):1:yl(2))),yl(1):1:yl(2),'k.','MarkerSize',3)
hold on;plot(xl(1):0.5:xl(2),8*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
hold on;plot(xl(1):0.5:xl(2),13*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
end
c = colorbar;
c.Position=[0.49 0.3 0.02 0.04]

