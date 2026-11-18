function [accuracy,accuracy_chance,c_mat]=classifydata(data,labs,cvIndices, win, original_data, Fs)
% data = (channel, time, trials)
%determine cvIndices with cvpartition(n,'KFold',k)
%labs =labels
% win = window width in which accuracy is computed
% since sampling frequency is much higher for EMG, try downsampling (using resample()) the
% envelope of the signal (or resample(data^2)) or extract features in the
% window (e.g. mean, power (alpha band, ...), etc.)
% adjust signal detection to thresholding instead of cue related selection
c_mat = [];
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

for kf=1:kfolds
    indstest=find(cvind==kf);
    indstrain=find(cvind~=kf);
    parfor n=win+1:N % round(0.74*Fs)    
        % disp(n)
        
        % train_section = (data(:,n-win:n,indstrain));
        % test_section = (data(:,n-win:n,indstest));
        % features: band power
        
        % [Xtrain, f] = pwelch(Xtrain,[],[],[],Fs);
        % Xtrain = log10(Xtrain);
        % delta=[];theta=[];alpha=[];beta=[];gamma=[];

        % relative band power
        % for j=1:size(train_section,3)
        %     total_bp = bandpower(squeeze(train_section(:,:,j))', Fs, [0.5 70]);
        %     delta(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [0.5 4])./total_bp;
        %     theta(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [4 8])./total_bp;
        %     alpha(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [8 13])./total_bp;
        %     beta(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [13 30])./total_bp;
        %     gamma(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [30 70])./total_bp;
        % end
        % Xtrain = [delta' theta' alpha' beta' gamma'];
        
        %absolute band power
       %  for j=1:size(train_section,3)
       %      % total_bp = bandpower(squeeze(train_section(:,:,j))', Fs, [0.5 70]);
       %      delta(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [0.5 4]);
       %      theta(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [4 8]);
       %      alpha(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [8 13]);
       %      beta(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [13 30]);
       %      gamma(:,j) = bandpower(squeeze(train_section(:,:,j))', Fs, [30 70]);
       %  end
       % 
       % Xtrain = log10([delta' theta' alpha' beta' gamma']);
       % 
       % 
       % delta=[];theta=[];alpha=[];beta=[];gamma=[];
       % %  for j=1:size(test_section,3)
       % %      total_bp = bandpower(squeeze(test_section(:,:,j))', Fs, [0.5 70]);
       % %      delta(:,j) = bandpower(squeeze(test_section(:,:,j))', Fs, [0.5 4])./total_bp;
       % %      theta(:,j) = bandpower(squeeze(test_section(:,:,j))', Fs, [4 8])./total_bp;
       % %      alpha(:,j) = bandpower(squeeze(test_section(:,:,j))', Fs, [8 13])./total_bp;
       % %      beta(:,j)= bandpower(squeeze(test_section(:,:,j))', Fs, [13 30])./total_bp;
       % %      gamma(:,j) = bandpower(squeeze(test_section(:,:,j))', Fs, [30 70])./total_bp;
       % %  end
       %  % Xtest = [delta' theta' alpha' beta' gamma'];
       %  for j=1:size(test_section,3)
       %      % total_bp = bandpower(squeeze(test_section(:,:,j))', Fs, [0.5 70]);
       %      delta(:,j) = bandpower(squeeze(test_section(:,:,j))', Fs, [0.5 4]);
       %      theta(:,j) = bandpower(squeeze(test_section(:,:,j))', Fs, [4 8]);
       %      alpha(:,j) = bandpower(squeeze(test_section(:,:,j))', Fs, [8 13]);
       %      beta(:,j)= bandpower(squeeze(test_section(:,:,j))', Fs, [13 30]);
       %      gamma(:,j) = bandpower(squeeze(test_section(:,:,j))', Fs, [30 70]);
       %  end      
       %  Xtest = log10([delta' theta' alpha' beta' gamma']);
       % 
       % 
       % 

        % feature: samples in window
        Xtrain=permute(data(:,n-win:n,indstrain),[3 1 2]);
        % Xtrain=permute(original_data(:,n*6-win*6:n*6,indstrain),[3 1 2]);
        Xtrain=Xtrain(:,:);
        Ytrain=labs(indstrain);
        % % % 
        Xtest=permute(data(:,n-win:n,indstest),[3 1 2]);
        % % Xtest=permute(original_data(:,n*6-win*6:n*6,indstest),[3 1 2]);
        Xtest=Xtest(:,:);
        Ytest=labs(indstest);
        
        %training set
        % Xtrainzc = FeatureZerocrossings(original_data(:,n*6-win*6:n*6,indstrain));
        % Xtrain = FeatureMean(train_section);
        % Xtrainm = FeatureMax(train_section);
        % Xtrains = FeatureSlope(train_section);
        % Xtrainv = FeatureVar(train_section);
        % Xtrainr = FeatureRMS(original_data(:,n*6-win*6:n*6,indstrain));
        % Xtrainmel = FeatureMel(original_data(:,n*6-win*6:n*6,indstrain), 1200);
        % Ytrain = labs(indstrain);
        
        % test set
        % Xtestzc = FeatureZerocrossings(original_data(:,n*6-win*6:n*6,indstest));
        % Xtest = FeatureMean(test_section);
        % Xtestm = FeatureMax(test_section);
        % Xtests = FeatureSlope(test_section);
        % Xtestv = FeatureVar(test_section);
        % Xtestr = FeatureRMS(original_data(:,n*6-win*6:n*6,indstest));
        % Xtestmel = FeatureMel(original_data(:,n*6-win*6:n*6,indstest), 1200);
        % Ytest = labs(indstest);

        % features: mean of envelope, slope, variance and max in window
        % Xtrain = [Xtrain Xtrains Xtrainm Xtrainzc Xtrainv];
        % Xtrain = [Xtrainmel Xtrain];
        % Xtrain = [Xtrain Xtrainm Xtrains Xtrainv];
        % Xtest = [Xtestmel Xtest];
        % Xtest = [Xtest Xtests Xtestm Xtestzc Xtestv];
        % Xtest = [Xtest Xtestm Xtests Xtestv];
        
        % model_svm = fitcecoc(Xtrain, Ytrain);
        % Ypred = predict(model_svm, Xtest);
        [model_lda] = lda_train(Xtrain,Ytrain); %Train on training data
        [Ypred] = lda_predict(model_lda,Xtest); %Test on testing data
        c_matrix=confusionmat(Ytest,Ypred); %Compute confusion matrix
        [accuracy(n,kf),kappa(n,kf)] = statsOfMeasure(c_matrix); %Estimate accuracy
        % disp([kf n accuracy(n,kf)])


        %Get chance level by permuting randomly the input matrix Xtest
        permuted_inds=randsample(length(Ytest),length(Ytest));
        Xtestperm=Xtest(permuted_inds,:);

        % Ypred = predict(model_svm, Xtestperm);

        [Ypred] = lda_predict(model_lda,Xtestperm); %Test on testing data
        c_matrix=confusionmat(Ytest,Ypred); %Compute confusion matrix
        % c_mat = c_mat + c_matrix;
        [accuracy_chance(n,kf),kappa_chance(n,kf)] = statsOfMeasure(c_matrix); %Estimate accuracy        
    end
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