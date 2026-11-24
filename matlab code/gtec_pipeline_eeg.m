clear all, clc, close all


sub = 2;
block = 1;

%% loading data
data = load_xdf(sprintf("Sub%d/block%d.xdf",sub,block));

for i = 1:length(data)
    if data{i}.info.name == "EEGstreamANTNeuro 000013"
        i_eeg = i;
    end
    if data{i}.info.name == "UB-2009.07.07"
        i_emg = i;
    end 
    if data{i}.info.name == "Stringstream"
        i_marker = i;
    end
end

emgnf = double(data{i_emg}.time_series);
emgtime=data{i_emg}.time_stamps;
% eegtime=data{i_eeg}.time_stamps;



if sub == 1
    Fs = 512;
else
    Fs = 2400;
end
Fsds = 256;
marker=data{i_marker}.time_series;
marker = marker(1:end);
markertime=data{i_marker}.time_stamps;
markertime = markertime(1:end);

markervector=zeros(size(emgtime));
markers=zeros(size(marker));
for i = 1:length(markertime)
    [mm,ii] = min(abs(emgtime-markertime(i)));
    markervector(ii) = str2double(marker(i));
    markers(i) = str2double(marker(i));
end

% save("markersSub1.mat", "markers");

eegnf = double(data{i_eeg}.time_series);
eegtime = data{i_eeg}.time_stamps;
eegtimeds = resample(eegtime,Fsds, 512);
eeg_chan = data{i_eeg}.info.desc.channels.channel;

%% filtering

muscle = ["Levator labii superioris", "Orbicularis oris superior", "Zygomaticus major", "Buccinator and Risorius", "Masseter", "Depressor anguli oris", "Orbicularis oris inferior", "Mentalis"];
if sub == 1
   [b,a]= butter(4,[20]/(Fs/2),'high'); 
else
    [b,a]= butter(4,[20 400]/(Fs/2),'bandpass');
end
emg=filtfilt(b,a,emgnf');
[emg] = remove50(emg,Fs);
emg=emg';


eeg = load(sprintf("Sub%d/DATAicaclean%d.mat",sub,block));
eeg = eeg.data;

% CAR
careeg = eeg - mean(eeg([1:31 33:64],:),1);

% MRCP
[b,a]= butter(4,[5]/(Fsds/2),'low'); 
mrcp=filtfilt(b,a,eeg');
mrcp=mrcp';

[b,a]= butter(4,[5]/(Fsds/2),'low'); 
carmrcp=filtfilt(b,a,careeg');
carmrcp=carmrcp';

% figure;
% tiledlayout(4,2)
% % title("Filtered data - 15-1000Hz  ")
% for m = 1:8
%     nexttile;
%     hold on
%     box on
%     plot(emgtime - emgtime(1), emg(m,:)/1000)
%     xlabel("time in s")
%     xlim([0,emgtime(end)-emgtime(1)])
%     ylabel("amplitude in mV")
%     title(sprintf("%s", muscle(m)))
%     hold off
% end
%% PSD
% CalcSpectrum(eeg(10,:), Fsds);

%% marker alignment
mrcp = resample(mrcp', 16, Fsds);
mrcp = mrcp';
carmrcp = resample(carmrcp', 16, Fsds);
carmrcp = carmrcp';
% % eegtimeds = resample(eegtime,16, Fsds);
Fsmrcp = 16;
inds = zeros(size(markertime));
indseeg = zeros(size(markertime));
indsmrcp = zeros(size(markertime));
for i=1:length(markertime)
    [mm,ii]=min(abs(emgtime-markertime(i)));
    inds(i)=ii;
    [mm,ii]=min(abs(eegtime-markertime(i)));
    indseeg(i)=round(ii*Fsds/512);
    indsmrcp(i)=round(ii*Fsmrcp/512);
end
%% calculate envelope
no_breaks = [inds(1):inds(30),inds(31):inds(60),inds(61):inds(90),inds(91):inds(120),inds(121):inds(end)];
for m=1:8
    emg(m,:) = emg(m,:) - mean(emg(m,:));
    [emg_env(m,:), ~] = envelope(emg(m,:),floor(0.1*Fs), "rms"); 
    % emg_env(m,:) = emg_env(m,:)/max(emg_env(m,no_breaks));
end

%% extracting phonemes with alignment on movement onset (for EMG, to be added for EEG)
% rm_out = zeros(size(inds));
MATclass = zeros(8,4*Fs+1, 30*5);
MATclass_env = zeros(size(MATclass));
% MATclasseeg = zeros(64,7*Fsds+1, 30*5);
% MATclassmrcp = zeros(64,7*Fsmrcp+1, 30*5);
for j=1:length(markers)
    % utterance = emg_env(:,inds(j)-0.5*Fs:inds(j)+0.5*Fs);
    % utterance = utterance./max(utterance,[],2);
    % utterance = smooth(mean(utterance,1),Fs*0.0125);
    % [peak, peak_i] = max(utterance);
    % [~,k20] = min(abs(flip(utterance(1:peak_i)) - 0.2*peak_i));
    % onset = peak_i - k20 + 1;
    for m = 1:8
        % MATclass(m,:,j) = emg(m, inds(j)-2*Fs+onset-Fs/2:inds(j)+onset-Fs/2+2*Fs);
        % MATclass_env(m,:,j) = emg_env(m, inds(j)-2*Fs+onset-Fs/2:inds(j)+onset-Fs/2+2*Fs);
        MATclass(m,:,j) = emg(m, inds(j)-2*Fs:inds(j)+2*Fs);
        MATclass_env(m,:,j) = emg_env(m, inds(j)-2*Fs:inds(j)+2*Fs);
    end
    for e = 1:64
        onset1 = round(onset*Fsds/Fs) - Fsds/2;
        onset2 = round(onset*Fsmrcp/Fs) - Fsmrcp/2;
        MATclasseeg(e,:,j) = eeg(e, indseeg(j)-3*Fsds:indseeg(j)+4*Fsds);
        MATclassmrcp(e,:,j) = mrcp(e, indsmrcp(j)-3*Fsmrcp:indsmrcp(j)+4*Fsmrcp);
        MATclasseeg_mo(e,:,j) = eeg(e, indseeg(j)-3*Fsds+onset1:indseeg(j)+4*Fsds +onset1);
        MATclassmrcp_mo(e,:,j) = mrcp(e, indsmrcp(j)-3*Fsmrcp+onset2:indsmrcp(j)+4*Fsmrcp+onset2);
        MATclassmrcp_mo_car(e,:,j) = carmrcp(e, indsmrcp(j)-3*Fsmrcp+onset2:indsmrcp(j)+4*Fsmrcp+onset2);
        MATclassmrcp_car(e,:,j) = carmrcp(e, indsmrcp(j)-3*Fsmrcp:indsmrcp(j)+4*Fsmrcp);
    end
end

%% removing outliers (IQR)
% check with boxplot of peaks if it works

peaks = max(MATclass_env,[],2);
peaks = peaks(:,:);

outlier = zeros(1,150);
for p = 1:5
    ind = find(markers==p);
    % p95 = prctile(peaks(:,ind),95,2);
    p95 = iqr(peaks(:,ind),2);
    for m=1:8
        outlier(ind) = outlier(ind) | (peaks(m,ind) > (9*p95(m)+median(peaks(m,ind))));
    end
end

MATclassrm = MATclass;
MATclass_envrm = MATclass_env;

mark = markers;
MATclassrm(:,:,logical(outlier)) = [];
MATclass_envrm(:,:,logical(outlier)) = [];
mark(logical(outlier)) = [];
p = peaks;
p(:,logical(outlier)) = [];
figure;
t = tiledlayout(8,2);
title(t,sprintf("Outliers removed: %d", sum(outlier)))
for m=1:8
    nexttile;
    boxplot(peaks(m,:),markers)
    ylim([0, max(peaks(m,:))])
    nexttile;
    boxplot(p(m,:),mark)
    ylim([0, max(peaks(m,:))])
end
%% removing outliers (z-score)
% peaks = max(MATclass_env,[],2);
% peaks = peaks(:,:);
% 
% outlierz = zeros(1,150);
% for p = 1:5
%     ind_loud = find(markers==p);
%     z = zscore(peaks(:,ind_loud),0,1);
%     for m=1:8
%         outlierz(ind_loud) = outlierz(ind_loud) | (z(m,:) > 2.46);
%     end
% end
% MATclass(:,:,logical(outlierz)) = [];
% MATclass_env(:,:,logical(outlierz)) = [];
% markers(:,logical(outlierz)) = [];
%% normalizing

MATclass = MATclass./max(MATclass(:,:),[],2);
MATclass_env = MATclass_env./max(MATclass_env(:,:),[],2);

MATclassrm = MATclassrm./max(MATclassrm(:,:),[],2);
MATclass_envrm = MATclass_envrm./max(MATclass_envrm(:,:),[],2);

%% removing offset/noise floor

MATclass_env = MATclass_env - min(MATclass_env, [], 2);
MATclass_envrm = MATclass_envrm - min(MATclass_envrm, [], 2);
%% skewness
% % skew = skewness(emg_env(:,no_breaks),0,2);
% skew = skewness(MATclass_envrm(:,:),0,2);
% % kurt = kurtosis(emg_env(:,no_breaks),0,2);
% kurt = kurtosis(MATclass_envrm(:,:),0,2);
% 
% % rejecting channels with high noise
% % chans = 1:8;
% % chans = chans(abs(skew)>1);
% figure;
% tiledlayout(4,2)
% for m = 1:8
%     nexttile;
%     hold on
%     histogram(MATclass_envrm(m,:,:))
% 
%     title(sprintf("skewness %2.2f; kurtosis = %3.2f",skew(m),kurt(m)))
% end

%% combining recording block 1 and 2

% if block == 1
%     save(sprintf("Sub%d/EEGextracted.mat",sub), "MATclasseeg", "MATclasseeg_mo", ...
%         "MATclassmrcp", "MATclassmrcp_mo", "MATclassmrcp_car", "MATclassmrcp_mo_car", "markers")
%     % save(sprintf("Sub%d/EEGextracted.mat",sub), "MATclasseeg",  ...
%     %     "MATclassmrcp",  "MATclassmrcp_car", "markers")
%     if sub ~= 4
%         save(sprintf("Sub%d/EMGextracted.mat",sub), "MATclass_env", "markers", "MATclass_envrm", "mark")
%     end
% else
%     MAT2 = load(sprintf("Sub%d/EEGextracted.mat",sub));
%     MAT = MAT2.MATclasseeg;
%     MATclasseeg = cat(3,MAT,MATclasseeg);
% 
%     MAT = MAT2.MATclassmrcp;
%     MATclassmrcp = cat(3,MAT,MATclassmrcp);
% 
%     % MAT = MAT2.MATclasseeg_mo;
%     % MATclasseeg_mo = cat(3,MAT,MATclasseeg_mo);
%     % 
%     % MAT = MAT2.MATclassmrcp_mo;
%     % MATclassmrcp_mo = cat(3,MAT,MATclassmrcp_mo);
%     % 
%     % MAT = MAT2.MATclassmrcp_mo_car;
%     % MATclassmrcp_mo_car = cat(3,MAT,MATclassmrcp_mo_car);
% 
%     MAT = MAT2.MATclassmrcp_car;
%     MATclassmrcp_car = cat(3,MAT,MATclassmrcp_car);
% 
%     mark2 = MAT2.markers;
%     markers = [mark2 markers];
%     save(sprintf("Sub%d/EEGextracted2.mat",sub), "MATclasseeg", "MATclasseeg_mo", ...
%         "MATclassmrcp", "MATclassmrcp_mo", "MATclassmrcp_car", "MATclassmrcp_mo_car", "markers")
%     % save(sprintf("Sub%d/EEGextracted2.mat",sub), "MATclasseeg",  ...
%     %     "MATclassmrcp",  "MATclassmrcp_car", "markers")
% 
%     if ~ismember(sub, [1,2,4])
%         MAT2 = load(sprintf("Sub%d/EMGextracted.mat", sub)); 
%         MAT = MAT2.MATclass_env;
%         MATclass_env = cat(3,MAT,MATclass_env);
%         MAT = MAT2.MATclass_envrm;
%         MATclass_envrm = cat(3,MAT,MATclass_envrm);
%         mark2 = MAT2.markers;
%         % markers = [mark2 markers];
%         mark2 = MAT2.mark;
%         mark = [mark2 mark];
%         save(sprintf("Sub%d/EMGextracted2.mat",sub), "MATclass_env", "markers", "mark", "MATclass_envrm")
%     end
%     if sub==4
%         save(sprintf("Sub%d/EMGextracted2.mat",sub), "MATclass_env", "markers", "mark", "MATclass_envrm")
%     end
% end

%%
% CalcSpectrum(emg(7,:), Fs);
%% SNR (select noisy area by hand)
% figure;
% for m=1:8
%     subplot(4,2,m)
%     hold on
%     plot(emgtime - emgtime(1), emg_env(m,:))
%     xlim([0,emgtime(end)-emgtime(1)])
%     % noise = emg_env(m,616865:673508);
%     % noise = emg_env(m,1472*Fs:1476*Fs);
%     % SNR = 20*log(mean(max(MATclass_env(m,:,:),[],2),'all')/(mean(noise)+std(noise)));
%     % title(sprintf("SNR = %.0f", SNR))
%     xlabel("time in s")
%     ylabel(sprintf("normalized \n amplitude"))
%     hold off
% end

%% random plot to check for cue alignment
% figure;
% hold on
% % plot(emgtime, emg_env(5,:))
% plot(eegtimeds, mrcp(7,:))
% xlabel('time in s')
% ylabel('amplitude in µV')
% stem(markertime, markers/5000,'|')
% hold off

%% Plotting all extracted phonemes

phonemes = {"sh(ship)","ee(tree)","oo(book)","p(pizza)","ar(car)"};
phonemetime = (0:1/Fs:(size(MATclass_env, 2) -1)/Fs) - 2;
% 
% for m=1:8
%     figure('Units', 'centimeters', 'Position',[10,10, 25, 5]);
%     sgtitle(sprintf("Loud phonemes - %s", muscle(m)))
%     for p = 1:5
%         ind_loud = find(markers==p);
%         % ind_loud = ind_loud(20:end);
%         for i=1:length(ind_loud)
%             subplot(1,5,p);
%             hold on
%             box on
%             title(phonemes(p))
%             plot(phonemetime, MATclass_env(m,:,ind_loud(i)));
%             xlabel("t in s");
%             ylabel("normalized amplitude")
%             xlim([-2,2])
%             ylim([0,1])
%         end
%     end
% end
% 
%% Plotting mean of extracted phonemes
% c = {'r', 'g', 'b','c','m'};
% figure;
% tiledlayout(2,4)
% for m = 1:8
%     nexttile
%     hold on
%     box on
%     title(sprintf("%s", muscle(m)))
%     for p = 1:5
%         ind_loud = find(mark==p);
%         mean_emg = mean(MATclass_envrm(m,:,ind_loud),3);
%         stderr = std(MATclass_envrm(m,:,ind_loud),[],3)./sqrt(length(ind_loud));
%         k(p) = plot(phonemetime, mean_emg', c{p});
%         h = fill([phonemetime, fliplr(phonemetime)], ...
%             [mean_emg+stderr, fliplr(mean_emg-stderr)], c{p});
%         set(h, 'EdgeColor', 'none', 'FaceAlpha', 0.2)
%         xlabel("time in s");
%         ylabel("normalized amplitude")
%         xlim([-2,2])
%         % ylim([0,0.2])
%     end
% end
% legend(k,phonemes)


%% Plotting MRCPs

chans = readlocs('locs.ced');
topo_eeg = double.empty;
for p = 1:5
    ind_loud = find(markers==p);
    % topo_eeg_ = min(mean(MATclasseeg(:,:,ind_loud),3),[],2);
    topo_eeg_ = mean(MATclassmrcp(:,:,ind_loud),3);
    topo_eeg = [topo_eeg topo_eeg_];
    % topo_eeg = topo_eeg(:,ceil(14.4*Fsds));
end
figure;
plottopo(topo_eeg,'chanlocs', chans, 'frames', 7*Fsmrcp+1, 'chans', [1:31 33:64], 'limits', [-2000 3000 0 0]);%, 'legend', phonemes, 'showleg', 'on');

%% classification of EEG

% % cv = cvpartition(length(markers), "KFold", 5);
% load('cv.mat')
% [acceegbp, chanceeegbp] = classifydata_bp(MATclasseeg, markers, cv , Fsds, [], Fsds);
% fprintf("Maximum Accuracy abs. bandpower: %2.2f %% \n",max(mean(acceegbp,2))*100);
% [acceegmrcp, chanceeegmrcp] = classifydata(MATclassmrcp, markers, cv , Fsmrcp/2, [], Fsmrcp);
% fprintf("Maximum Accuracy MRCPs: %2.2f %% \n",max(mean(acceegmrcp,2))*100)

%% plot accuracy vs.time

% phonemetime = (0:1/Fsds:(size(MATclasseeg, 2) -1)/Fsds) - 3;
% figure;
% hold on;
% plot(phonemetime(1:end-1), mean(acceegbp*100,2), '-');
% plot(phonemetime, ones([1,length(phonemetime)])*mean(chanceeegbp*100,"all", "omitnan"), '--')
% xlabel("t in s");
% title("absolute band power, CAR, w = 1s")
% ylabel("Accuracy (%)")
% xlim([-3,4])
% ylim([0, 100])

%% Topoplot of avg MRCP at max accuracy

% figure;
% [~,maxacc] = max(mean(acceegmrcp,2));
% t = tiledlayout(1,5);
% for p = 1:5
%     ind_loud = find(markers==p);
%     topo_eeg = mean(MATclassmrcp(:,maxacc,ind_loud),3);
% 
%     nexttile
%     hold on
%     title(phonemes(p))
%     topoplot(topo_eeg,'locs.ced')
% end
% cbar('vert',0,[-1 1]*max(abs(carmrcp),[],"all"))
% ylabel("Amplitude (µV)")

%% phonemes vs. bandpower at max accuracy
% phonemes(6) = {"all trials"};
% figure;
% [~,maxacc] = max(mean(acceegbp,2));
% t = tiledlayout(6,5,"TileSpacing","none");
% for p = 1:6
%     delta=[];theta=[];alpha=[];beta=[];gamma=[];total_bp=[];
%     if p == 6
%         ind_loud = 1:length(markers);
%     else
%         ind_loud = find(markers==p);
%     end
%     topo_eeg = MATclasseeg(:,maxacc-Fsds:maxacc,ind_loud);
%     for j=1:length(ind_loud)
%         total_bp(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fsds, [0.5 70]);
%         delta(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fsds, [0.5 4]);
%         theta(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fsds, [4 8]);
%         alpha(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fsds, [8 13]);
%         beta(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fsds, [13 30]);
%         gamma(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fsds, [30 70]);
%     end
%     delta = mean(delta./total_bp,2);
%     theta = mean(theta./total_bp,2);
%     alpha = mean(alpha./total_bp,2);
%     beta = mean(beta./total_bp,2);
%     gamma = mean(gamma./total_bp,2);
% 
%     % delta = mean(log10(delta),2);
%     % theta = mean(log10(theta),2);
%     % alpha = mean(log10(alpha),2);
%     % beta = mean(log10(beta),2);
%     % gamma = mean(log10(gamma),2);
%     nexttile
%     hold on
%     h1 = text(-0.8,-0.35,phonemes(p), 'FontWeight', 'bold');
%     set(h1, 'rotation', 90)
% 
%     if p == 1
%         title("Delta")
%     elseif p == 6
%         colorbar('southoutside');
%     end
%     topoplot(delta,'locs.ced');
%     clim([0 max(delta,[],"all")])
% 
%     nexttile
%     if p == 1
%         title("Theta")
%     elseif p == 6
%         colorbar('southoutside');
%     end
%     topoplot(theta,'locs.ced');
%     clim([0 max(theta,[],"all")])
% 
%     nexttile
%     if p == 1
%         title("Alpha")
%     elseif p == 6
%         colorbar('southoutside');
%     end
%     topoplot(alpha,'locs.ced');
%     clim([0 max(alpha,[],"all")])
% 
%     nexttile
%     if p == 1
%         title("Beta")
%     elseif p == 6
%         colorbar('southoutside');
%     end
%     topoplot(beta,'locs.ced');
%     clim([0 max(beta,[],"all")])
% 
%     nexttile
%     if p == 1
%         title("Gamma")
%     elseif p == 6
%         colorbar('southoutside');
%     end
%     topoplot(gamma,'locs.ced');
%     clim([0 max(gamma,[],"all")])
% end

%% ERDS maps

% dat = MATclasseeg;
% snew=[];TRIG=[];
% tr = zeros(size(dat,2),1);
% tr(3*Fsds+1) = 1;
% for j=1:size(dat,3)
%     snew=[snew;squeeze(dat(:,:,j))'];
%     TRIG=[TRIG;[1;zeros(size(dat,2)-1,1)]];
%     % TRIG=[TRIG;tr];
% end
% time=(0:size(dat,2)-1)/Fsds -3; %adjust
% hh.TRIG=(find(TRIG==1));
% hh.SampleRate=Fsds;
% hh.Classlabel=ones(size(dat,3),1);
% 
% % maps=calcErdsMap(double(snew), hh, [0 0 time(end)], [5 30],'sig','boot','ref',[0 2]); 
% maps=calcErdsMap(double(snew), hh, [1 0 7], [5 30],'sig','boot','ref',[1 2.5]); %adjust
% for chn = 1:length(maps.ERDS)
%     sig_matrix = (maps.ERDS{chn}.cl > 0 & maps.ERDS{chn}.cu > 0) |...
%     (maps.ERDS{chn}.cl < 0 & maps.ERDS{chn}.cu < 0);
%     maps.ERDS{chn}.erds = sig_matrix .* maps.ERDS{chn}.erds;
% end
% counter_plots = 1; 
% % Iterates through all subplots
% for i_rows = 1:size(maps.ERDS,1)
%     for i_cols = 1:size(maps.ERDS,2)
%         ma(counter_plots)=max(maps.ERDS{counter_plots}.erds(:));
%         mi(counter_plots)=min(maps.ERDS{counter_plots}.erds(:));
%         counter_plots=counter_plots+1;
%     end
% end
% maa=max(abs([ma(:);mi(:)]));
% Ntrials=size(dat,3);
% 
% 
% %indsf=[1:1:25 27 29 32:34 37:39]; %adjust
% indsf = 1:64;
% 
% figure;
% for j=1:64
%     subtightplot (8, 8, indsf(j), [0.05 0.03], [0.05 0.05], [0.03 0.03]);
%     imagesc(maps.t_plot-3,maps.f_plot,100*maps.ERDS{j}.erds');
%     load erdscolormap;
%     colormap(erdcolormap);
%     set(gca,'YDir','normal')
%     % temp=squeeze(MA(:,:,:));
%     % temp
%     set(gca, 'clim', [-120 120]);
%     % set(gca, 'clim', [-maa maa]*100);
%     if ismember(j, 1:8:64)
%         ylabel('Hz')
%     end
%     if ismember(j,57:64)
%         xlabel('s')
%     end
%     title(sprintf('%s',chans(indsf(j)).labels),'FontWeight','bold')
%     yl=ylim;
%     xl=xlim;
%     hold on;plot(zeros(1,length(yl(1):1:yl(2))),yl(1):1:yl(2),'k.','MarkerSize',3)
%     hold on;plot(xl(1):0.5:xl(2),8*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
%     hold on;plot(xl(1):0.5:xl(2),13*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
% end
% c = colorbar;
% c.Position=[0.49 0.3 0.02 0.04];

%% Classification of EMG (adjust classifydata.m to include wanted features)

% cv = cvpartition(length(markers), "KFold", 5);
% [acc120, chance120] = classifydata_emg(MATclass_env(:,:,:), markers, cv ,round(0.6*Fs), MATclass); % exclude broken channels
% 
% fprintf("Maximum Accuracy EMG: %2.2f %% \n",max(mean(acc120,2))*100);

% figure;
% sgtitle("Loud phonemes")
% for m=1:8
%     subplot(4,2,m);
%     hold on
%     yyaxis right
%     plot(phonemetime(1:end-1), smoothdata(acc120,1,'movmean',100)*100, '-')
%     plot(phonemetime, ones([1,length(phonemetime)])*mean(chance120*100,"all", "omitnan"), '--')
%     title(muscle(m))
%     xlabel("t in s");
%     ylabel("Accuracy (%)")
%     xlim([-1,3])
%     for p = 1:5
%         yyaxis left
%         ylim([0,1])
%         ind_loud = find(markers==p);
%         pmat = permute(MATclass_env(m,:,ind_loud), [3,1,2]);
%         ylabel('Normalized Amplitude')
%         plot(phonemetime, mean(pmat(:,:),1)); 
%         set(gca, "ColorOrder", colormap(sky(5)))
%     end
% end

% %%
%  for m= 1:8
% figure; hold on;
% plot(emgtime,emgnf(m,:))
% plot(emgtime,emg(m,:)); xlabel("time in s"); ylabel("amplitude in µV"); title(sprintf("%s", muscle(m)));
% end

function [spec, freq_axis] = CalcSpectrum(data, Fs)
    windowFactor = 12;
    window = nextprime(windowFactor*Fs);
    overlap = nextprime(windowFactor*Fs/3);
    npointdft = windowFactor*Fs;
    [spec,freq_axis] = pwelch(data,window,overlap,npointdft,Fs);
    figure;
    hold on
    plot(freq_axis,mean(sqrt(abs(spec)),2));
    set(gca,'YScale','log');
    % set(gca,'Ylim',[10^-3 10^1]);
    set(gca,'Xlim',[1 Fs/2]);
    xlabel('frequency (Hz)');
    ylabel('amplitude (µV/Hz)');
end