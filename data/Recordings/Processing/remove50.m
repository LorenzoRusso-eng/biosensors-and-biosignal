function [s] = remove50(s,Fs)

for i=1:((Fs/2)/50)-1
    d = designfilt('bandstopiir','FilterOrder',2, ...
               'HalfPowerFrequency1',50*i-1,'HalfPowerFrequency2',50*i+1, ...
               'DesignMethod','butter','SampleRate',Fs);
    s = filtfilt(d,s);
end  