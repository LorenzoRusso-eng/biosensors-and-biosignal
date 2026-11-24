% Script to compute ERDS maps 

% Clear all variables
clear all;

% Paths to .gdf reader
addpath('gdf_reader');

% Read GDF files
[s, h, e] = gdf_multiread ( '../raw_eeg/*.gdf', 'DATAFORMAT', 'MATRIX', 'UPSAMPLEMODE', 'NEAREST' );

% Select some EEG channels
Chans = 13
s = s(:,[1:Chans]);

% Extract sample rate
fs = double ( e.sample_rate );

CLhand = find(e.event_code==770);
CLfoot = find(e.event_code==771);

% Class's positions hand
ClassPosH = e.position(CLhand);
% Class's positions feet
ClassPosF = e.position(CLfoot);

TrainTrig = [ClassPosH(1:(round(2*length(ClassPosH)/3))) ClassPosF(1:(round(2*length(ClassPosF)/3)))]';
TestTrig = [ClassPosH((round(2*length(ClassPosH)/3))+1:end) ClassPosF((round(2*length(ClassPosF)/3))+1:end)]';
TrainCL = [ones(length(ClassPosH(1:round((2*length(ClassPosH)/3)))),1)*770; ones(length(ClassPosF(1:(round(2*length(ClassPosF)/3)))),1)*771];
TestCL = [ones(length(ClassPosH((round(2*length(ClassPosH)/3))+1:end)),1)*770; ones(length(ClassPosF((round(2*length(ClassPosF)/3))+1:end)),1)*771];




htrain.TRIG = double(TrainTrig); % (in samples)
htrain.SampleRate = fs;
htrain.Classlabel = TrainCL;

htest.TRIG = TestTrig; % (in samples)
htest.SampleRate = fs;
htest.Classlabel = TestCL;


%% Extract and modify event labels and positions

% Replace NaNs in data to make filtering possible
aNanReplacement = rand([1,length(s(isnan(s)))]) * 1e-100;
aNanReplacement = aNanReplacement - mean ( aNanReplacement );

s(isnan(s)) = aNanReplacement;


%% Configure channel epoch based EEGLAB outlier rejection

% Filter raw_eeg between 4 and 40 Hz
d = fdesign.bandpass('N,Fst1,Fp1,Fp2,Fst2',12,1/(fs/2),4/(fs/2),40/(fs/2),45/(fs/2));
hF = design(d,'IIR','SOSScaleNorm','linf');
%fvtool(h);
Sig = filter(hF,s,2);

  aPossibleSpatFilters = [

           -0.25                 0.00                0.00         ...
    -0.25   1.00  -0.25   0.00   0.00   0.00   0.00  0.00   0.00  ...
           -0.25                 0.00                0.00;        ...

            0.00                -0.25                0.00         ...
     0.00   0.00   0.00  -0.25   1.00  -0.25   0.00  0.00   0.00  ...
            0.00                -0.25                0.00;        ...

            0.00                 0.00               -0.25         ...
     0.00   0.00   0.00   0.00   0.00   0.00  -0.25  1.00  -0.25  ...
            0.00                 0.00               -0.25;        ...

                            ]';
                        
%                             aPossibleSpatFilters = [
% 
%                            -0.25        0.00        0.00          ...
%                      -0.25  1.00 -0.25  0.00  0.00  0.00  0.00    ...
%                            -0.25        0.00        0.00;          ...
% 
%                             0.00       -0.25        0.00          ...
%                       0.00  0.00 -0.25  1.00 -0.25  0.00  0.00    ...
%                             0.00       -0.25        0.00;          ...
% 
%                             0.00        0.00       -0.25          ...
%                       0.00  0.00  0.00  0.00 -0.25  1.00 -0.25    ...
%                             0.00        0.00       -0.25;          ...
% 
%                             ]';
% 	
                        
              
            
Lap = Sig * aPossibleSpatFilters;

t = [-3, 0, 7]; 
f_borders = [4, 30]; 
t_ref = [-2.5, -0.5];


Chan = {'C3', 'Cz', 'C4'}

%plot Training data

for k = 1:length(Chan)
hand = calcErdsMap(Lap(:,k), htrain, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.01, 'heading',[Chan{k} ' hand Train'], 'class', 770);
plotErdsMap(hand)

foot = calcErdsMap(Lap(:,k), htrain, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.01, 'heading',[Chan{k} ' foot Train'], 'class', 771);
plotErdsMap(foot)

plotErdsDiff(hand, foot)
end

%%plot test data

for k = 1:length(Chan)
hand = calcErdsMap(Lap(:,k), htest, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.01, 'heading',[Chan{k} ' hand Test'], 'class', 770);
plotErdsMap(hand)

foot = calcErdsMap(Lap(:,k), htest, t, f_borders,'ref',t_ref,'sig','boot','alpha', 0.01, 'heading',[Chan{k} ' foot Test'], 'class', 771);
plotErdsMap(foot)

plotErdsDiff(hand, foot)
end


