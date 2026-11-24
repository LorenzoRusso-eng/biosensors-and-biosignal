close all, clear all, clc

Fsemg = 2400;
Fseeg = 256;
Fsmrcp = 16;
markers = []; %classes
MRCP = double.empty;
CARMRCP = double.empty;
EMG = cell(1,10);
EMGout = cell(1,10);
emgmarker = cell(1,10);
EEG = double.empty;
trig = [];
phonemes = {"sh(ship)","ee(tree)","oo(book)","p(pizza)","ar(car)","all trials"};
chans = readlocs('locs.ced');

for sub = 1:10
    if sub == 1
        EMG2 = load(sprintf("Sub%d/EMGextracted.mat", sub));
        EEG2 = load(sprintf("Sub%d/EEGextracted.mat", sub));
    elseif ismember(sub, [2]) 
        EMG2 = load(sprintf("Sub%d/EMGextracted.mat", sub));
        EEG2 = load(sprintf("Sub%d/EEGextracted2.mat", sub));
    else
        EMG2 = load(sprintf("Sub%d/EMGextracted2.mat", sub));
        EEG2 = load(sprintf("Sub%d/EEGextracted2.mat", sub));
    end
    
    mark = EEG2.markers;
    % markers = [markers mark];
    markers{sub} = mark;
    mark_emg{sub} = mark;
    EEG{sub} = EEG2.MATclasseeg;
    % EEG = cat(3,EEG,EEG_);
    % EEG{s} = EEG_(:,Fseeg+1:5*Fseeg,:); % cutting to same window length as EMG

    mrcp = EEG2.MATclassmrcp;
    % MRCP = cat(3,MRCP,mrcp);
    MRCP{sub} = mrcp(:,Fsmrcp+1:5*Fsmrcp,:);
    % for sub = 1:10
    % EEG{sub} = EEG{sub}(:,Fseeg+1:5*Fseeg,:);
    % end
    mrcp = EEG2.MATclassmrcp;
    % MRCP = cat(3,MRCP,mrcp);
    % MRCP{sub} = mrcp(:,Fsmrcp+1:5*Fsmrcp,:);
    carmrcp = EEG2.MATclassmrcp_car;
    CARMRCP = cat(3,CARMRCP,carmrcp);

    EMG_ = EMG2.MATclass_env;
    if sub == 4
        EMG_ = EMG_(:,:,1:150);
        mark_emg{4} = mark(1:150);
    %     emgmarker{sub} = EMG2.markers(end-149:end);
    % else
    %     emgmarker{sub} = EMG2.markers;
    end
    if sub == 3
        EMG_ = EMG_(:,:,[1:150,226:end]);
        mark_emg{3} = mark([1:150,226:end]);
    end
    if sub == 2
        mark_emg{2} = mark(151:end);
    end
    EMG{sub} = EMG_;
    EMGout_ = EMG2.MATclass_envrm;
    EMGout{sub} = EMGout_;
    % emgmarker{sub} = EMG2.markers;
end

%% skewness and kurtosis
skew = zeros([8,10]);
kurt = zeros([8,10]);
for sub = 1:10
    skew(:,sub) = skewness(EMGout{sub}(:,:),0,2);
    % skew(:,sub) = skew(:,sub)./max(skew(:,sub));
    kurt(:,sub) = kurtosis(EMGout{sub}(:,:),0,2);
    % kurt(:,sub) = kurt(:,sub)./max(kurt(:,sub));
end

skew_ = skew./max(skew,[],1);
skew_av = mean(skew_,2);
skew_std = std(skew_,[],2);
kurt_ = kurt./max(kurt,[],1);
kurt_av = mean(kurt_,2);
kurt_std = std(kurt_,[],2);



%% remove emg channels

for s = 1:10
    for m = fliplr(1:8)
        temp_emg = EMG{s}(:,:);
        if skew(m,s) < 1
            sprintf("SUB: %d; Muscle: %d",s,m)

            % EMG{s}(m,:,:) = [];
        end
    end
end
%% remove outliers

for s = 1:10
    % EEG
    dat_eeg = EEG{s};
    dat_eeg = dat_eeg - mean(dat_eeg([1:31 33:64],:,:),1);
    rej=[];
    for i=1:size(dat_eeg,3)
        temp=(abs(dat_eeg([1:31 33:64],:,i)));
        inds=find(abs(temp(:))>100);
        if(isempty(inds)==0)
            rej=[rej;i];
        end
    end
    
    dat_eeg(:,:,rej)=[];
    dat_eeg = dat_eeg - mean(dat_eeg([1:31 33:64],:,:),1);
    EEG{s} = dat_eeg;
    MRCP{s}(:,:,rej)=[];
    markers{s}(rej)=[];

    %EMG
    peaks = max(EMG{s},[],2);
    peaks = peaks(:,:);

    outlier = zeros(1,300);
    for p = 1:5
        ind = find(mark_emg{s}==p);
        p95 = iqr(peaks(:,ind),2);
        for m=1:size(EMG{s},1)
            outlier(ind) = outlier(ind) | (peaks(m,ind) > (9*p95(m)+median(peaks(m,ind))));
        end
    end

    mark_emg{s}(logical(outlier)) = [];
    EMG{s}(:,:,logical(outlier)) = [];
end

%% skewness and kurtosis
% skew2 = zeros([8,10]);
% kurt2 = zeros([8,10]);
% for sub = 1:10
%     skew2(:,sub) = skewness(EMG{sub}(:,:),0,2);
%     % skew(:,sub) = skew(:,sub)./max(skew(:,sub));
%     kurt2(:,sub) = kurtosis(EMG{sub}(:,:),0,2);
%     % kurt(:,sub) = kurt(:,sub)./max(kurt(:,sub));
% end
% skew_av2 = mean(skew,2);
% kurt_av2 = mean(kurt,2);

%% EMG accuracy
% marksi = [1,150; 151,300; 451,750; 901,1050; 1051,1350; 1351,1650; 1651, 1950; 1951,2250; 2251,2550;2551,2850];
% 
% % MaxAcc =[0.2667,0.38,0.252,0.4467,0.4903,0.5103];
% % MaxAcci=[2.8203,2.5521,2.0378,2.8725,1.8713,2.6175];
for sub = 1:10
    % cmat = zeros(5,5);
    % cv = cvpartition(length(mark_emg{sub}), "KFold", 5);
    % save(sprintf("cvemg%d.mat",sub),"cv");
    load(sprintf("cvemg%d.mat",sub));
    if sub == 1
        [accemg, chanceemg,cmatrix, tSNE,tmark] = classifydata_emg(EMG{sub}*1000,...
            mark_emg{sub}, cv ,512/2, [], 512); 
    else
         [accemg, chanceemg,cmatrix, tSNE,tmark] = classifydata_emg(EMG{sub}*1000,...
            mark_emg{sub}, cv ,Fsemg/2, [], Fsemg); 
    end
    [maxacc_,maxacci_] = max(mean(accemg,2));
    MaxAcc(sub) = maxacc_;
    if sub == 1
        MaxAcci(sub) = maxacci_/512;
    else
        MaxAcci(sub) = maxacci_/Fsemg;
    end

    % figure
    % t = tiledlayout(1,2);
    % nexttile
    % gscatter(tSNE(:,1), tSNE(:,2), tmark)
    % lgd = legend;        
    % lgd.String = cellstr(phonemes(1:5));
    % nexttile
    % cm = confusionchart(cmat,cellstr(phonemes(1:5)));
    % cm.RowSummary = 'row-normalized';
    % cm.ColumnSummary = 'column-normalized';
    % title(t, sprintf("Sub %d, Accuracy %2.2f %%", sub, MaxAcc(sub)*100))
    % f = gcf;                 
    % exportgraphics(f, sprintf("EMG_tsne%d.png",sub));
    % % MaxAcc(sub) = maxacc/10;
    % MaxAcci(sub) = round(maxacci/10);
 
end
for s=1:10
    fprintf("Maximum Accuracy EMG Sub %d: %2.2f %% at %1.2f s\n",s,mean(MaxAcc(s))*100,mean(MaxAcci(s))-2);
end
%% MRCPs
timestamps = 2.5:0.125:4;

% dat = MRCP;
% dat_ind = markers;
% rej=[];
% for i=1:size(dat,3)
%     temp=(abs(dat([1:31 33:64],:,i)));
%     inds=find(abs(temp(:))>100);
%     if(isempty(inds)==0)
%         rej=[rej;i];
%     end
% end
% dat(:,:,rej)=[];
% dat_ind(rej) = [];
% dat = dat - mean(dat([1:31 33:64],:,:),1);
% 
% topo_eeg = double.empty;
% for p = 1:5
%     ind_loud = find(dat_ind==p);
%     % topo_eeg_ = min(mean(MATclasseeg(:,:,ind_loud),3),[],2);
%     topo_eeg_ = mean(dat(:,Fsmrcp:6*Fsmrcp,ind_loud),3);
%     topo_eeg = [topo_eeg topo_eeg_];
%     % topo_eeg = topo_eeg(:,ceil(14.4*Fsds));
% end
% figure;
% plottopo(topo_eeg,'chanlocs', chans, 'frames', 5*Fsmrcp+1, 'chans', [1:31 33:64], ...
%     'limits', [-2000 3000 0 0], 'ydir', 1);%, 'legend', phonemes(1:5), 'showleg', 'on');
% 
% topo_eeg = double.empty;
% for p = 1:5
%     ind_loud = find(dat_ind==p);
%     % topo_eeg_ = min(mean(MATclasseeg(:,:,ind_loud),3),[],2);
%     topo_eeg_ = mean(dat(:,Fsmrcp:6*Fsmrcp,ind_loud),3);
%     figure;
%     title(phonemes(p))
%     plottopo(topo_eeg_,'chanlocs', chans, 'frames', 5*Fsmrcp+1, 'chans', [1:31 33:64], ...
%     'limits', [-2000 3000 0 0], 'ydir', 1);%, 'legend', phonemes(1:5), 'showleg', 'on');
% end
% 
% topo_eeg = mean(dat(:,Fsmrcp:6*Fsmrcp,:),3);
% figure;
% plottopo(topo_eeg,'chanlocs', chans, 'frames', 5*Fsmrcp+1, 'chans', [1:31 33:64], ...
%     'limits', [-2000 3000 0 0], 'ydir', 1);%, 'legend', phonemes(1:5), 'showleg', 'on');
% 
% 
%% Topoplot of avg MRCP at max accuracy
% 
% 
MaxAcc = zeros([1,10]); 
MaxAcci = zeros([1,10]);

for sub = 1:10
    maxacc = 0; 
    maxacci = 0;
    % 
    % cv = cvpartition(length(markers{sub}), "KFold", 5);
    % save(sprintf("cvmrcp%d.mat",sub),"cv");
    load(sprintf("cvmrcp%d.mat",sub));
    [acceegmrcp, chanceeegmrcp] = classifydata(MRCP{sub}, ...
                markers{sub}, cv , Fsmrcp/2, [], Fsmrcp);
        % if sub == 1
        %     [acceegmrcp, chanceeegmrcp] = classifydata(MRCP(:,:,1:150), ...
        %         markers(1:150), cv , Fsmrcp, [], Fsmrcp);
        % else
        %     [acceegmrcp, chanceeegmrcp] = classifydata(MRCP(:,:,(sub-2)*300+151:(sub-2)*300+450), ...
        %         markers((sub-2)*300+151:(sub-2)*300+450), cv , 0.5*Fsmrcp, [], Fsmrcp);
        % end
    [maxacc_,maxacci_] = max(mean(acceegmrcp,2));
        
    
    MaxAcc(sub) = maxacc_;
    MaxAcci(sub) = maxacci_;
end
for s = 1:10
fprintf("Maximum Accuracy MRCP Sub %d: %2.2f %% at %1.2f s\n",s,mean(MaxAcc(s))*100,mean(MaxAcci(s))/Fsmrcp-2);
end
% 
%%
timestamps = 2.5:0.125:4;
timestamps = timestamps -1;
dat = cat(3, MRCP{:});
dat_ind = cat(2,markers{:});
fig = figure;
% [~,maxacc] = max(mean(acceegmrcp,2));
t = tiledlayout(6,length(timestamps));
t.TileSpacing = 'none';   % options: 'loose','compact','tight','none'
t.Padding     = 'tight';
for p = 1:6

    for ts = 1:length(timestamps)
        if p==6
            ind_loud = 1:length(dat_ind);
        else
            ind_loud = find(dat_ind==p);
        end
        % topo_eeg = mean(MRCP(:,round(mean(MaxAcci)),ind_loud),3);
        topo_eeg = mean(dat(:,round(timestamps(ts)*Fsmrcp),ind_loud),3);
        nexttile
        hold on
        if ts == 1
            h1 = text(-10,10,phonemes(p),"Color",[0 0 0],'FontSize',11,'Units','points');%, 'FontWeight', 'bold');
            set(h1, 'rotation', 90)
        end
        if p == 1
            title(sprintf("%0.2f s", timestamps(ts)-2),"Color",[0 0 0],'FontSize',11,'Units','points')
        end

        topoplot(topo_eeg,'locs.ced');
        clim([-2.2,2.2])
    end
end
set(gcf,'Color', 'white');
drawnow;  % ensure axes positions are up-to-date

% Get axes positions (normalized to figure)
ax = findall(t, 'Type', 'Axes');        % returns axes objects in layout
pos = vertcat(ax.Position);             % Nx4 [x y w h]

% For a grid with 2 columns, compute middle x between left and right tiles
% Generalize: find unique column x centers then compute vertical separators
xCenters = pos(:,1) + pos(:,3)/2;
[~,~,colIdx] = unique(round(xCenters,6));   % cluster by column
colGroups = accumarray(colIdx, 1:length(colIdx), [], @(idx){idx});
% For each boundary between column groups compute x position
xCols = sort(unique(xCenters));
sepX = (xCols(1:end-1) + xCols(2:end))/2;

% Draw vertical separator lines in figure normalized coordinates

% y coordinates span from bottom padding to top padding of layout
yMin = min(pos(:,2));
yMax = max(pos(:,2) + pos(:,4));
annotation(fig, 'line', [0.298 0.298], [yMin yMax], ...
               'Color', [0 0 0], 'LineWidth', 1);
annotation(fig, 'line', [0.368 0.368], [yMin yMax], ...
               'Color', [0 0 0], 'LineWidth', 1);

c = colorbar;
c.Color = [0 0 0];
c.Layout.Tile = 'east';
c.Label.String = 'µV';
c.Label.Color = [0 0 0];
c.Label.Rotation = 90;
c.FontSize = 8.5;
c.Units = "points";

% 
%% phonemes vs. bandpower at max accuracy
% 
% MaxAcc = zeros([1,10]); 
% MaxAcci = zeros([1,10]);
for sub = 7:10

    % cv = cvpartition(length(markers{sub}), "KFold", 5);
    % save(sprintf("cvbp%d.mat",sub),"cv");
    load(sprintf("cvmrcp%d.mat",sub));
    [acceegbp, chanceeegbp] = classifydata2(EEG{sub}, ...
                markers{sub}, cv , Fseeg/2, [], Fseeg);
        % if sub == 1
        %     [acceegbp, chanceeegbp, cmat,tSNE] = classifydata_bp2(EEG([1:31 33:64],:,1:150), ...
        %         markers(1:150), cv , Fseeg, [], Fseeg);
        %     % if c == 1
        %     % figure;
        %     % t = tiledlayout(1,2);
        %     % nexttile
        %     % gscatter(tSNE(:,1),tSNE(:,2),markers(1:150))
        %     % lgd = legend;        
        %     % lgd.String = cellstr(phonemes(1:5));
        %     % end
        % else
        %     [acceegbp, chanceeegbp, cmat,tSNE] = classifydata_bp2(EEG([1:31 33:64],:,(sub-2)*300+151:(sub-2)*300+450), ...
        %         markers((sub-2)*300+151:(sub-2)*300+450), cv , Fseeg, [], Fseeg);
        %     % if c == 1
        %     % figure;
            % t = tiledlayout(1,2);
            % nexttile
            % gscatter(tSNE(:,1),tSNE(:,2),markers((sub-2)*300+151:(sub-2)*300+450))
            % lgd = legend;        
            % lgd.String = cellstr(phonemes(1:5));
            % end

    [maxacc,maxacci] = max(mean(acceegbp,2));

    MaxAcc(sub) = maxacc;
    MaxAcci(sub) = round(maxacci);

    fprintf("Maximum Accuracy abs. bandpower Sub %d: %2.2f %% at %1.2f s\n",sub,mean(MaxAcc(sub))*100,mean(MaxAcci(sub))/Fseeg-3);
    % nexttile
    % cm = confusionchart(cmatrix,cellstr(phonemes(1:5)));
    % cm.RowSummary = 'row-normalized';
    % cm.ColumnSummary = 'column-normalized';
    % title(t, sprintf("Sub %d, Accuracy %2.2f %%", sub, MaxAcc(sub)*100))
    % f = gcf;                                
    % exportgraphics(f, sprintf("BP_tsne%d.png",sub));
end
% for s = 1:6
% fprintf("Maximum Accuracy abs. bandpower Sub %d: %2.2f %% at %1.2f s\n",s,mean(MaxAcc(s))*100,mean(MaxAcci(s))/Fseeg-3);
% end 

%% phonemes vs. bandpower at max accuracy
clc
fprintf("window size = 1s \n")
% MaxAcc = zeros([1,10]); 
% MaxAcci = zeros([1,10]);
for sub = 1:10

    % cv = cvpartition(length(markers{sub}), "KFold", 5);
    % save(sprintf("cvbp%d.mat",sub),"cv");
    load(sprintf("cvmrcp%d.mat",sub));
    [acceegbp, chanceeegbp] = classifydata2(EEG{sub}, ...
                markers{sub}, cv , Fseeg, [], Fseeg);
        % if sub == 1
        %     [acceegbp, chanceeegbp, cmat,tSNE] = classifydata_bp2(EEG([1:31 33:64],:,1:150), ...
        %         markers(1:150), cv , Fseeg, [], Fseeg);
        %     % if c == 1
        %     % figure;
        %     % t = tiledlayout(1,2);
        %     % nexttile
        %     % gscatter(tSNE(:,1),tSNE(:,2),markers(1:150))
        %     % lgd = legend;        
        %     % lgd.String = cellstr(phonemes(1:5));
        %     % end
        % else
        %     [acceegbp, chanceeegbp, cmat,tSNE] = classifydata_bp2(EEG([1:31 33:64],:,(sub-2)*300+151:(sub-2)*300+450), ...
        %         markers((sub-2)*300+151:(sub-2)*300+450), cv , Fseeg, [], Fseeg);
        %     % if c == 1
        %     % figure;
            % t = tiledlayout(1,2);
            % nexttile
            % gscatter(tSNE(:,1),tSNE(:,2),markers((sub-2)*300+151:(sub-2)*300+450))
            % lgd = legend;        
            % lgd.String = cellstr(phonemes(1:5));
            % end

    [maxacc,maxacci] = max(mean(acceegbp,2));

    MaxAcc(sub) = maxacc;
    MaxAcci(sub) = round(maxacci);

    fprintf("Maximum Accuracy abs. bandpower Sub %d: %2.2f %% at %1.2f s\n",sub,mean(MaxAcc(sub))*100,mean(MaxAcci(sub))/Fseeg-3);
    disp(acceegbp(maxacci,:))
    % nexttile
    % cm = confusionchart(cmatrix,cellstr(phonemes(1:5)));
    % cm.RowSummary = 'row-normalized';
    % cm.ColumnSummary = 'column-normalized';
    % title(t, sprintf("Sub %d, Accuracy %2.2f %%", sub, MaxAcc(sub)*100))
    % f = gcf;                                
    % exportgraphics(f, sprintf("BP_tsne%d.png",sub));
end
%%
% 
%% 
figure('Color','white');
% maxacc = round(mean(MaxAcci));
maxacc = 3.97*Fseeg;
dat = cat(3, EEG{:});

% dat(:,:,rej)=[];
dat_ind = cat(2,markers{:});
% sub = 5;
% EEG_ = EEG(:,:,(sub-2)*300+151:(sub-2)*300+450);
% markers_ = markers((sub-2)*300+151:(sub-2)*300+450);
t = tiledlayout(6,5,"TileSpacing","none");
for p = 1:6
    delta=[];theta=[];alpha=[];beta=[];gamma=[];total_bp=[];
    if p == 6
        % ind_loud = 1:length(markers);
        ind_loud = 1:length(dat_ind);
    else
        % ind_loud = find(markers==p);
        ind_loud = find(dat_ind==p);
    end
    % topo_eeg = EEG(:,maxacc-Fseeg:maxacc,ind_loud);
    topo_eeg = dat(:,maxacc-Fseeg:maxacc,ind_loud);
    for j=1:length(ind_loud)
        total_bp(:,j)= bandpower(squeeze(topo_eeg(:,:,j))', Fseeg, [0.5 70]);
        delta(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fseeg, [0.5 4]);
        theta(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fseeg, [4 8]);
        alpha(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fseeg, [8 13]);
        beta(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fseeg, [13 30]);
        gamma(:,j) = bandpower(squeeze(topo_eeg(:,:,j))', Fseeg, [30 70]);
    end
    delta = mean(delta./total_bp,2);
    theta = mean(theta./total_bp,2);
    alpha = mean(alpha./total_bp,2);
    beta = mean(beta./total_bp,2);
    gamma = mean(gamma./total_bp,2);

    nexttile
    hold on
    h1 = text(-15,10,phonemes(p), 'FontWeight', 'bold','FontSize',11,'Units','points');
    set(h1, 'rotation', 90)
    if p == 1
        title("Delta",'FontSize',11,'Units','points')
    elseif p == 6
        colorbar('southoutside');
    end
    topoplot(delta,'locs.ced');
    clim([min(delta,[],"all") max(delta,[],"all")])

    nexttile
    if p == 1
        title("Theta",'FontSize',11,'Units','points')
    elseif p == 6
        colorbar('southoutside');
    end
    topoplot(theta,'locs.ced');
    clim([min(theta,[],"all") max(theta,[],"all")])

    nexttile
    if p == 1
        title("Alpha",'FontSize',11,'Units','points')
    elseif p == 6
        colorbar('southoutside');
    end
    topoplot(alpha,'locs.ced');
    clim([min(alpha,[],"all") max(alpha,[],"all")])

    nexttile
    if p == 1
        title("Beta",'FontSize',11,'Units','points')
    elseif p == 6
        colorbar('southoutside');
    end
    topoplot(beta,'locs.ced');
    clim([min(beta,[],"all") max(beta,[],"all")])

    nexttile
    if p == 1
        title("Gamma",'FontSize',11,'Units','points')
    elseif p == 6
        colorbar('southoutside');
    end
    topoplot(gamma,'locs.ced');
    clim([min(gamma,[],"all") max(gamma,[],"all")])
end

%% ERDS maps
% 
% erds_maps = zeros([1537,26,64]);
erds_maps = zeros([1793,26,64]);
for sub = 1:10
    dat = EEG{sub};
    rej=[];
    for i=1:size(dat,3)
        temp=(abs(dat([1:31 33:64],:,i)));
        inds=find(abs(temp(:))>100);
        if(isempty(inds)==0)
            rej=[rej;i];
        end
    end
    dat(:,:,rej)=[];
    dat = dat - mean(dat([1:31 33:64],:,:),1);
    snew =[]; TRIG = [];
    
    % tr = zeros(size(dat,2),1);
    % tr(3*Fseeg+1) = 1;
    for j = 1:size(dat,3)
        snew = [snew;squeeze(dat(:,:,j))'];
        TRIG = [TRIG;[1;zeros(size(dat,2)-1,1)]];
        % TRIG=[TRIG;tr];
    end

    time = (0:size(dat,2)-1)/Fseeg ; %adjust
    hh.TRIG = (find(TRIG==1));
    hh.SampleRate = Fseeg;
    hh.Classlabel = ones(size(dat,3),1);

    % maps=calcErdsMap(double(snew), hh, [0 0 time(end)], [5 30],'sig','boot','ref',[0 2]); 
    maps=calcErdsMap(double(snew), hh, [0 0 7], [5 30], 'ref',[1 3]); %adjust
    for chn = 1:length(maps.ERDS)
        erds_maps(:,:,chn) =  erds_maps(:,:,chn) + maps.ERDS{chn}.erds;
    end
    % for chn = 1:length(maps.ERDS)
    %     % sig_matrix = (maps.ERDS{chn}.cl > 0 & maps.ERDS{chn}.cu > 0) |...
    %     % (maps.ERDS{chn}.cl < 0 & maps.ERDS{chn}.cu < 0);
    %     % maps.ERDS{chn}.erds = sig_matrix .* maps.ERDS{chn}.erds;
    %     % erds_maps(:,:,chn) = erds_maps(:,:,chn) + maps.ERDS{chn}.erds;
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

end

% dim = ndims(erds_maps{1});
% h= zeros([1537,26,64]);
% 
% for sub = 1
%     for chn = 1:64
%         h(:,:,chn) = h(:,:,chn) + erds_maps{sub,chn};
%     end
% end
% %
% indsf = 1:64;
%%
figure;
 x = [37 4 34 1 2 3 35 8 40 ...
     5 33 38 19 6 19 39 36 7 ...
     58 9 41 10 42 11 43 12 59 ...
     14 44 15 45 16 46 17 47 18 ...
     62 48 54 21 26 22 57 49 63 ...
     20 24 50 48 51 52 27 53 23 ...
     60 30 55 29 64 56 31 28 61];

for j=1:63
    subtightplot (7, 9, j, [0.05 0.03], [0.05 0.05], [0.03 0.03]);

    imagesc(maps.t_plot-3,maps.f_plot,100*erds_maps(:,:,x(j))'/10);
    % load erdscolormap;
    set(gca,'YDir','normal')
    % temp=squeeze(MA(:,:,:));
    % temp
    clim([-120 120]);
    colormap(bluewhitered);

    % set(gca, 'clim', [-maa maa]*100);
    if ismember(j, 1:9:63)
        ylabel('Hz')
    end
    if ismember(j,55:63)
        xlabel('s')
    end
    title(sprintf('%s',chans(x(j)).labels),'FontWeight','bold')
    yl=ylim;
    xl=xlim;
    hold on;plot(zeros(1,length(yl(1):1:yl(2))),yl(1):1:yl(2),'k.','MarkerSize',3)
    hold on;plot(xl(1):0.5:xl(2),8*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
    hold on;plot(xl(1):0.5:xl(2),13*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
end
c = colorbar;
c.Position=[0.45 0.28 0.01 0.04];

%%
% indsf = [1:31 33:64];

% figure;
% % axis equal;
% % axis = [-1,1,-1,1];
% 
% 
% xpos = [chans.Y];
% ypos = [chans.X];
% zpos = [chans.Z];
% 
% zpos = (zpos-min(zpos))/(max(zpos)-min(zpos));
% xpos = -xpos.*(3.5-zpos*2);
% ypos = ypos.*(3.5-zpos*0.25);
% xpos = xpos - min(xpos);
% xpos = xpos/max(xpos);
% ypos = ypos - min(ypos);
% ypos = ypos/max(ypos);
% 
% cx = mean(xpos); cy = mean(ypos);
% for j=1:63
% 
% 
%     dx = xpos(j) - cx;
%     dy = ypos(j) - cy;
%     r = sqrt(dx.^2 + dy.^2) + eps;
% 
%     % displacement amount: tune factor (alpha) to control spread
%     % alpha = 0.1;            % try 0.01..0.1
%     % disp = alpha * (1 - zpos(j));  % far points (z small) get larger push
% 
%     alpha = 0.04;   % overall displacement strength (try 0.01..0.1)
%     sx = 2;       % x-axis scale factor (reduce to shrink x spread)
%     sy = 2;       % y-axis scale factor (increase to enlarge y spread)
%     pow = 0.001;      % nonlinearity (<1 compresses large r, >1 exaggerates)
% 
%     % Compute axis-specific displacement, apply nonlinear attenuation, clamp
%     base = alpha * (1 - zpos(j));            % far points get larger push
%     att = (r .^ pow);                  % non-linear dependence on radius
%     disp_x = (dx ./ r) .* base .* sx .* att;
%     disp_y = (dy ./ r) .* base .* sy .* att;
% 
% 
%     x2 = xpos(j) - disp_x;
%     y2 = ypos(j) + disp_y;
% 
%     pos = [x2+0.1, y2+0.1, 0.08, 0.078]*0.8;
%     % subplot('Position', pos)
%     ax = axes('Position', pos);
%     hold on
%     box on
%     imagesc(maps.t_plot-3,maps.f_plot, 100*erds_maps(:,:,indsf(j))'/10);
%     % load erdscolormap;
%     set(gca,'YDir','normal')
%     xlim([-3,4])
%     % temp=squeeze(MA(:,:,:));
%     % temp
%     clim([-120 120]);
%     colormap(bluewhitered);
% 
%     % set(gca, 'clim', [-maa maa]*100);
%     % if ismember(j, 1:8:64)
%         ylabel('Hz')
%     % end
%     % if ismember(j,57:64)
%         xlabel('s')
%     % end
%     title(sprintf('%s',chans(indsf(j)).labels),'FontWeight','bold')
%     yl=ylim;
%     xl=xlim;
%     hold on;plot(zeros(1,length(yl(1):1:yl(2))),yl(1):1:yl(2),'k.','MarkerSize',3)
%     hold on;plot(xl(1):0.5:xl(2),8*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
%     hold on;plot(xl(1):0.5:xl(2),13*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
% end
% % c = colorbar;
% % c.Position=[0.49 0.3 0.02 0.04];
% % %%
% % % % for i =1:10
% % % %     cvshort = cvpartition(300, "KFold", 5);
% % % %     save(sprintf("cvshort%d.mat",i),"cv")
% % % % end
% 
% %%
% indsf = [1:31 33:64];
% figure;
% % axis equal;
% % axis = [-1,1,-1,1];
% 
% 
% x = [chans.Y];
% y = [chans.X];
% z = [chans.Z];
% 
% % 1) put on unit sphere (center at mean)
% x = x - mean(x);  y = y - mean(y);  z = z - mean(z);
% r3 = sqrt(x.^2 + y.^2 + z.^2) + eps;
% x = x ./ r3;  y = y ./ r3;  z = z ./ r3;
% 
% % 2) spherical coords: azimuth (theta), colatitude (phi)
% theta = atan2(y, x);         % -pi..pi
% phi   = acos(max(-1,min(1,z))); % 0..pi (colatitude from +X-Y plane up)
% 
% % 3) azimuthal equidistant projection
% R = phi;                     % linear: planar radius = colatitude
% xp = R .* cos(theta);
% yp = R .* sin(theta);
% 
% % 4) optional nonlinearity to reduce extreme outer spread (tune gamma<1 compresses)
% gamma = 1;                % try 0.6..1.0
% rp = (sqrt(xp.^2 + yp.^2)).^gamma;
% theta2 = atan2(yp, xp);
% xp = rp .* cos(theta2);
% yp = rp .* sin(theta2);
% 
% 
% % 5) axis-specific scaling (reduce x spread, increase y spread)
% sx = 1; sy = 1.5;         % tune sx<1 to shrink x spread, sy>1 to enlarge y
% xp = xp * sx;
% yp = yp * sy;
% % 6) normalize/center into [0,1] if desired
% xp = xp - min(xp); xp = xp ./ max(xp);
% yp = yp - min(yp); yp = yp ./ max(yp);
% 
% 
% for j=1:63
% 
% 
% 
% 
%     pos = [xp(j)+0.1, yp(j)+0.1, 0.08, 0.078]*0.8;
%     % subplot('Position', pos)
%     ax = axes;
%     set(ax, 'Position', pos);
%     set(ax,'LooseInset',max(get(ax,'TightInset'),0));
% 
%     hold on
%     box on
%     C = 100*erds_maps(:,:,indsf(j))'/10;
%     imagesc(ax, 'CData', C, ...
%            'XData', [min(maps.t_plot)-3, max(maps.t_plot)-3], ...
%            'YData', [min(maps.f_plot),      max(maps.f_plot)]);
%     % imagesc(maps.t_plot-3,maps.f_plot, 100*erds_maps(:,:,indsf(j))'/10);
%     % load erdscolormap;
%     set(gca,'YDir','normal')
%     % xlim([-3,4])
%     xlim(ax,[min(maps.t_plot)-3 max(maps.t_plot)-3]);
%     ylim(ax,[min(maps.f_plot)      max(maps.f_plot)]);
%     % temp=squeeze(MA(:,:,:));
%     % temp
%     clim([-120 120]);
%     colormap(bluewhitered);
% 
%     % set(gca, 'clim', [-maa maa]*100);
%     % if ismember(j, 1:8:64)
%         ylabel('Hz')
%     % end
%     % if ismember(j,57:64)
%         xlabel('s')
%     % end
%     title(sprintf('%s',chans(indsf(j)).labels),'FontWeight','bold')
%     yl=ylim;
%     xl=xlim;
%     hold on;plot(zeros(1,length(yl(1):1:yl(2))),yl(1):1:yl(2),'k.','MarkerSize',3)
%     hold on;plot(xl(1):0.5:xl(2),8*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
%     hold on;plot(xl(1):0.5:xl(2),13*ones(1,length(xl(1):0.5:xl(2))),'k.','MarkerSize',0.1)
% end

%% Band significance
% close all
figure();
data = [8.05,-1.93,-0.37,0.1,10.37];
bar(["Delta", "Theta","Alpha", "Beta","Gamma"],data,'LineStyle','none')

errhigh = [7.52 3.29 2.77 1.96 4.41];
errlow  = [9.48 5.7 2.36 1.48 5.85];            

hold on

% er = errorbar(1:5,data,errlow,errhigh);    
er = errorbar(1:5,data,[6.17 2.68 1.48 1.25 3.7].\sqrt(10));    
er.Color = [0 0 0];                            
er.LineStyle = 'none';  
ax = gca;
ax.YGrid = "on";

ylabel('$\Delta$ Accuracy (\%)')
fontsize(gcf,11, 'points')
hold off
% 
set(groot, 'defaultTextInterpreter','latex');
set(groot, 'defaultLegendInterpreter','latex');
set(groot, 'defaultAxesTickLabelInterpreter','latex');