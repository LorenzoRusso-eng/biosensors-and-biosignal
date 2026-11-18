function [accuracy,accuracy_chance,c_mat,tSNE,mark]=classifydata(emg_data, eeg_data,labs,cvIndices, win, original_data, Fsemg, Fseeg,t)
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

N = size(eeg_data,2) - 1;

%Train-test using sLDA and cross-validation
accuracy=nan(N,kfolds);
accuracy_chance=nan(N,kfolds);
kappa=nan(N,kfolds);
kappa_chance=nan(N,kfolds);

tSNE = [];
win_eeg = win*Fseeg;
win_emg = win*Fsemg;
delta=[];theta=[];alpha=[];beta=[];gamma=[];
% n=round(3.74*Fseeg);


for kf=1:kfolds
    indstest=find(cvind==kf);
    indstrain=find(cvind~=kf);
    %n = round(2.55266*Fsemg);
    % n = round(2.75*Fseeg);
    for n = round(t*Fseeg)%2*Fseeg:3*Fseeg%win_eeg+1:N %round(2.455*Fseeg)
        section = eeg_data(:,n-win_eeg:n,:);
         
        %absolute band power
        for j=1:size(section,3)
            delta(:,j) = bandpower(squeeze(section(:,:,j))', Fseeg, [0.5 4]);
            theta(:,j) = bandpower(squeeze(section(:,:,j))', Fseeg, [4 8]);
            alpha(:,j) = bandpower(squeeze(section(:,:,j))', Fseeg, [8 13]);
            beta(:,j) = bandpower(squeeze(section(:,:,j))', Fseeg, [13 30]);
            gamma(:,j) = bandpower(squeeze(section(:,:,j))', Fseeg, [30 70]);
        end

        Xdata = log10([delta' theta' alpha' beta', gamma']);
        
        % MRCP samples
        % Xtrain=permute(eeg_data(:,n-win_eeg:n,indstrain),[3 1 2]);
        % Xtrain=Xtrain(:,:);
        % % % % 
        % Xtest=permute(eeg_data(:,n-win_eeg:n,indstest),[3 1 2]);
        % Xtest=Xtest(:,:);

        n_emg = round(n*Fsemg/Fseeg);
        train_section = (emg_data(:,n_emg-win_emg:n_emg,indstrain));
        test_section = (emg_data(:,n_emg-win_emg:n_emg,indstest));

        Ytrain=labs(indstrain);
        Ytest=labs(indstest);
        % 
        %training set
        Xtrain = FeatureMean(train_section);
        Xtrainm = FeatureMax(train_section);
        Xtrains = FeatureSlope(train_section);
        Xtrainv = FeatureVar(train_section);

        % test set
        Xtest = FeatureMean(test_section);
        Xtestm = FeatureMax(test_section);
        Xtests = FeatureSlope(test_section);
        Xtestv = FeatureVar(test_section);

        Xtrain_eeg = Xdata(indstrain,:);
        Xtest_eeg = Xdata(indstest,:);
        % 
        % features: mean of envelope, slope, variance and max in window
        Xtrain = [Xtrain Xtrainm Xtrains Xtrainv Xtrain_eeg];
        Xtest = [Xtest Xtestm Xtests Xtestv Xtest_eeg];
        
        % Xtrain = [Xtrain Xtrainm Xtrains Xtrainv];
        % Xtest = [Xtest Xtestm Xtests Xtestv];
        % 

        % Xtrain = Xtrain_eeg;
        % Xtest = Xtest_eeg;

        tSNE = tsne([Xtrain;Xtest]);
        mark = [Ytrain, Ytest];
        
        % model_svm = fitcecoc(Xtrain, Ytrain);
        % Ypred = predict(model_svm, Xtest);
        [model_lda] = lda_train(Xtrain,Ytrain); %Train on training data
        [Ypred] = lda_predict(model_lda,Xtest); %Test on testing data
        c_matrix=confusionmat(Ytest,Ypred); %Compute confusion matrix
        [accuracy(n,kf),kappa(n,kf)] = statsOfMeasure(c_matrix); %Estimate accuracy
        % disp([kf n accuracy(n,kf)])
        c_mat = c_mat + c_matrix;
        %Get chance level by permuting randomly the input matrix Xtest
        permuted_inds=randsample(length(Ytest),length(Ytest));
        Xtestperm=Xtest(permuted_inds,:);
        % Ypred = predict(model_svm, Xtestperm);
        [Ypred] = lda_predict(model_lda,Xtestperm); %Test on testing data
        c_matrixch=confusionmat(Ytest,Ypred); %Compute confusion matrix
        [accuracy_chance(n,kf),kappa_chance(n,kf)] = statsOfMeasure(c_matrixch); %Estimate accuracy        
    
    end

% mean_accuracy=100*nanmean(accuracy,2); %average over all fold
% mean_accuracy_chance=100*nanmean(accuracy_chance,2); %average over all fold
% mean_kappa=nanmean(kappa,2); %average over all fold
% mean_kappa_chance=nanmean(kappa_chance,2); %average over all fold

end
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


function [fvar] = FeatureVar(data)
    fvar = permute(var(data,[],2),[3 1 2]);
    fvar = fvar(:,:);
end
