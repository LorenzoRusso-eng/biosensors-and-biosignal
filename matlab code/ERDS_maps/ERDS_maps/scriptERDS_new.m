% Script to compute ERDS maps 

% Clear all variables
clear all;

% Paths to .gdf reader
addpath('gdf_reader');

% Read GDF files
[sig, h, events] = gdf_multiread ( '../raw_eeg/*.gdf', 'DATAFORMAT', 'MATRIX', 'UPSAMPLEMODE', 'NEAREST' );

% Select some EEG channels
Chans = 13;
sig = sig(:,[1:Chans]);

% Extract sample rate
fs = double ( events.sample_rate );

CL_r_hand = find(events.event_code==770);
CL_foot = find(events.event_code==771);
CL_l_hand = find(events.event_code==769);

% Class's positions hand
ClassPosRH = events.position(CL_r_hand);
% Class's positions feet
ClassPosF = events.position(CL_foot);
% Class's positions hand
ClassPosLH = events.position(CL_l_hand);

TrainTrig = [ClassPosRH(1:(round(2*length(ClassPosRH)/3))) ClassPosF(1:(round(2*length(ClassPosF)/3))) ClassPosLH(1:(round(2*length(ClassPosLH)/3)))]';
%TestTrig = [ClassPosRH((round(2*length(ClassPosRH)/3))+1:end) ClassPosF((round(2*length(ClassPosF)/3))+1:end) ClassPosRL((round(2*length(ClassPosRL)/3))+1:end)]';
TrainCL = [ones(length(ClassPosRH(1:round((2*length(ClassPosRH)/3)))),1)*770; ones(length(ClassPosF(1:(round(2*length(ClassPosF)/3)))),1)*771; ones(length(ClassPosLH(1:(round(2*length(ClassPosLH)/3)))),1)*769];
%TestCL = [ones(length(ClassPosRH((round(2*length(ClassPosRH)/3))+1:end)),1)*770; ones(length(ClassPosF((round(2*length(ClassPosF)/3))+1:end)),1)*771; ones(length(ClassPosLH((round(2*length(ClassPosLH)/3))+1:end)),1)*769];

TrainTrig = [ClassPosRH ClassPosF ClassPosLH]';
TrainCL = [ones(length(ClassPosRH),1)*770; ones(length(ClassPosF),1)*771; ones(length(ClassPosLH),1)*769 ];



htrain.TRIG = double(TrainTrig); % (in samples)
htrain.SampleRate = fs;
htrain.Classlabel = TrainCL;

% htest.TRIG = TestTrig; % (in samples)
% htest.SampleRate = fs;
% htest.Classlabel = TestCL;


%% Extract and modify event labels and positions

% Replace NaNs in data to make filtering possible
aNanReplacement = rand([1,length(sig(isnan(sig)))]) * 1e-100;
aNanReplacement = aNanReplacement - mean ( aNanReplacement );

sig(isnan(sig)) = aNanReplacement;


%% Configure channel epoch based EEGLAB outlier rejection

% Filter raw_eeg between 8 and 30 Hz
d = fdesign.bandpass('N,Fst1,Fp1,Fp2,Fst2',12,3/(fs/2),8/(fs/2),30/(fs/2),35/(fs/2));
h = design(d,'IIR','SOSScaleNorm','linf');
%fvtool(h);
Sig = filter(h,sig,2);

% % Filter raw_eeg between 4 and 40 Hz
% d = fdesign.bandpass('N,Fst1,Fp1,Fp2,Fst2',12,1/(fs/2),4/(fs/2),40/(fs/2),45/(fs/2));
% hF = design(d,'IIR','SOSScaleNorm','linf');
% %fvtool(h);
% Sig = filter(hF,sig,2);

%   aPossibleSpatFilters = [
% 
%            -0.25                 0.00                0.00         ...
%     -0.25   1.00  -0.25   0.00   0.00   0.00   0.00  0.00   0.00  ...
%            -0.25                 0.00                0.00;        ...
% 
%             0.00                -0.25                0.00         ...
%      0.00   0.00   0.00  -0.25   1.00  -0.25   0.00  0.00   0.00  ...
%             0.00                -0.25                0.00;        ...
% 
%             0.00                 0.00               -0.25         ...
%      0.00   0.00   0.00   0.00   0.00   0.00  -0.25  1.00  -0.25  ...
%             0.00                 0.00               -0.25;        ...
% 
%                             ]';
                        
                            aPossibleSpatFilters = [

                           -0.25        0.00        0.00          ...
                     -0.25  1.00 -0.25  0.00  0.00  0.00  0.00    ...
                           -0.25        0.00        0.00;          ...

                            0.00       -0.25        0.00          ...
                      0.00  0.00 -0.25  1.00 -0.25  0.00  0.00    ...
                            0.00       -0.25        0.00;          ...

                            0.00        0.00       -0.25          ...
                      0.00  0.00  0.00  0.00 -0.25  1.00 -0.25    ...
                            0.00        0.00       -0.25;          ...

                            ]';
	
                        
              
            
Lap = Sig * aPossibleSpatFilters;

t = [-3, 0, 5]; 
f_borders = [8, 30]; 
t_ref = [-2.5, -0.5];


Chan = {'C3', 'Cz', 'C4'}

%plot Training data

for k = 1:length(Chan)
hand_r = calcErdsMap(Lap(:,k), htrain, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.05, 'heading',[Chan{k} ' right hand Train'], 'class', 770);
plotErdsMap(hand_r)

foot = calcErdsMap(Lap(:,k), htrain, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.05, 'heading',[Chan{k} ' foot Train'], 'class', 771);
plotErdsMap(foot)

hand_l = calcErdsMap(Lap(:,k), htrain, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.05, 'heading',[Chan{k} ' left hand Train'], 'class', 769);
plotErdsMap(hand_l)

%plotErdsDiff(hand, foot)
end

% %%plot test data
% 
% for k = 1:length(Chan)
% hand_r = calcErdsMap(Lap(:,k), htest, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.01, 'heading',[Chan{k} ' hand Test'], 'class', 770);
% plotErdsMap(hand_r)
% 
% foot = calcErdsMap(Lap(:,k), htest, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.01, 'heading',[Chan{k} ' foot Test'], 'class', 771);
% plotErdsMap(foot)
% 
% hand_r = calcErdsMap(Lap(:,k), htest, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.01, 'heading',[Chan{k} ' hand Test'], 'class', 769);
% plotErdsMap(hand_r)
% 
% %plotErdsDiff(hand, foot)
% end


