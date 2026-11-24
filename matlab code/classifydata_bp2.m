function [accuracy,accuracy_chance,c_mat,tSNE]=classifydata_bp2(data,labs,cvIndices, win, original_data, Fs)
% data = (channel, time, trials)
%determine cvIndices with cvpartition(n,'KFold',k)
%labs =labels
% win = window width in which accuracy is computed
% since sampling frequency is much higher for EMG, try downsampling (using resample()) the
% envelope of the signal (or resample(data^2)) or extract features in the
% window (e.g. mean, power (alpha band, ...), etc.)
% adjust signal detection to thresholding instead of cue related selection
c_mat = zeros(5,5);
NObs = cvIndices.NumObservations;
kfolds = cvIndices.NumTestSets;

cvind = zeros([NObs,1]);
for i = 1:kfolds
    cvind = cvind + cvIndices.test(i)*i;
end

N = size(data,2) - 1;

%Train-test using sLDA and cross-validation
accuracy=nan(N,kfolds);
accuracy_chance=nan(N,kfolds);
kappa=nan(N,kfolds);
kappa_chance=nan(N,kfolds);

% Xtrain = zeros([120, 8]);
% Xtest = zeros([30, 8]);

delta=[];theta=[];alpha=[];beta=[];gamma=[];
n=round(3.74*Fs);
section = data(:,n-win:n,:);
 
%absolute band power
for j=1:size(section,3)
    delta(:,j) = bandpower(squeeze(section(:,:,j))', Fs, [0.5 4]);
    theta(:,j) = bandpower(squeeze(section(:,:,j))', Fs, [4 8]);
    alpha(:,j) = bandpower(squeeze(section(:,:,j))', Fs, [8 13]);
    beta(:,j) = bandpower(squeeze(section(:,:,j))', Fs, [13 30]);
    gamma(:,j) = bandpower(squeeze(section(:,:,j))', Fs, [30 70]);
end
 
Xdata = log10([delta' theta' alpha' beta' gamma']);
% [Xtsne,rm] = RejectOutliers(data,Xdata,labs);
tSNE = tsne(Xdata);
for kf=1:kfolds
    indstest=find(cvind==kf);
    indstrain=find(cvind~=kf);
    
    Xtrain = Xdata(indstrain,:);
    Xtest = Xdata(indstest,:);
    % disp(size(data(:,:,indstrain)))
    % [Xtrain,Ytrain] = RejectOutliers(data(:,:,indstrain),Xtrain,labs(indstrain));
    % [Xtest,Ytest] = RejectOutliers(data(:,:,indstest),Xtest,labs(indstest));
   Ytest=labs(indstest);
   Ytrain=labs(indstrain);
   % model_svm = fitcecoc(Xtrain, Ytrain);
   % Ypred = predict(model_svm, Xtest);
   [model_lda] = lda_train(Xtrain,Ytrain); %Train on training data
   [Ypred] = lda_predict(model_lda,Xtest); %Test on testing data
   c_matrix=confusionmat(Ytest,Ypred); %Compute confusion matrix
   [accuracy(n,kf),kappa(n,kf)] = statsOfMeasure(c_matrix); %Estimate accuracy
   % c_mat = c_mat + c_matrix;
   % disp([kf n accuracy(n,kf)])
   %Get chance level by permuting randomly the input matrix Xtest
   permuted_inds=randsample(length(Ytest),length(Ytest));
   Xtestperm=Xtest(permuted_inds,:);
   % Ypred = predict(model_svm, Xtestperm);
   [Ypred] = lda_predict(model_lda,Xtestperm); %Test on testing data
   c_matrix=confusionmat(Ytest,Ypred); %Compute confusion matrix
   
   
   [accuracy_chance(n,kf),kappa_chance(n,kf)] = statsOfMeasure(c_matrix); %Estimate accuracy        
   
end

% mean_accuracy=100*nanmean(accuracy,2); %average over all fold
% mean_accuracy_chance=100*nanmean(accuracy_chance,2); %average over all fold
% mean_kappa=nanmean(kappa,2); %average over all fold
% mean_kappa_chance=nanmean(kappa_chance,2); %average over all fold


end

function [zc] = FeatureZerocrossings(data)
    dims = size(data);
    zc = permute(data, [2,1,3]);
    zc = zc(:,:);
    zc = zerocrossrate(zc);
    zc = reshape(zc,[dims(3),dims(1)]);
end

function [fmean] = FeatureMean(data)
    fmean = permute(mean(data,2),[3 1 2]); 
    fmean = fmean(:,:);
end

function [fmax] = FeatureMax(data)
    fmax=permute(max(data,[],2),[3 1 2]);
    fmax=fmax(:,:);
end

function [slope] = FeatureSlope(data)
    slope1 = permute(data(:,1,:),[3 1 2]);
    slope1 = slope1(:,:);
    slope2 = permute(data(:,end,:),[3 1 2]);
    slope2 = slope2(:,:);
    slope = slope2 - slope1;
end

function [frms] = FeatureRMS(data)
    frms=permute(rms(data,2),[3 1 2]);
    frms=frms(:,:);
end

function [fvar] = FeatureVar(data)
    fvar = permute(var(data,[],2),[3 1 2]);
    fvar = fvar(:,:);
end

function [fmel] =FeatureMel(data, Fs)
    num_coeff = 6;
    dims = size(data);
    fmel = permute(data, [2,3,1]);
    fmel = fmel(:,:);
    [coeffs,delta,deltaDelta,loc] = mfcc(fmel, Fs, 'NumCoeffs', num_coeff, 'Window', hamming(dims(2)), 'OverlapLength', 0, 'LogEnergy', 'ignore');
    %display(size(delta))
    delta = delta(:,:);
    fmel = reshape(delta,[dims(3),dims(1)*num_coeff]);
    % display(size(fmel))
end

function [dat,dat_ind] = RejectOutliers(sec, data, labels)
            rej=[];
            dat = data;
            dat_ind = labels;
            for i=1:size(sec,3)
                temp=(abs(sec(:,:,i)));
                inds=find(temp(:)>100);
                if(isempty(inds)==0)
                    rej=[rej;i];
                end
            end
            dat(rej,:)=[];
            if ~isempty(labels)
                dat_ind(rej) = [];
            end
            % dat = dat - mean(dat(:,:,:),1);
end