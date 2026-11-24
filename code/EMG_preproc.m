clear all, clc, close all

project_dir = fileparts(fileparts(mfilename('fullpath')));
data_dir = fullfile(project_dir, 'data');
output_dir = fullfile(project_dir, 'results', 'emg_preproc');
matlab_dir = fullfile(project_dir, 'matlab code');
addpath(matlab_dir, fullfile(matlab_dir, 'load_xdf-1.11'));

subjects = [1, 3, 4, 5, 6, 7, 8, 9];

for sub = subjects
    preproc(sub, data_dir, output_dir);
end

function preproc(sub, data_dir, output_dir)
    subject = sprintf('Sub%d', sub);
    if sub == 1
        Fs = 512;
    else
        Fs = 2400;
    end

    MATclass = zeros(8, 4*Fs+1, 0);
    MATclass_env = zeros(size(MATclass));
    markers = [];
    trial_blocks = [];

    for block = 1:2
        xdf_path = fullfile(data_dir, subject, sprintf('block%d.xdf', block));
        if ~isfile(xdf_path)
            continue
        end
        fprintf('Elaborazione di %s, blocco %d\n', subject, block);
        [block_emg, block_env, block_markers] = preproc_block(xdf_path, Fs);
        if isempty(block_markers)
            continue
        end

        MATclass = cat(3, MATclass, block_emg);
        MATclass_env = cat(3, MATclass_env, block_env);
        markers = [markers, block_markers];
        trial_blocks = [trial_blocks, repmat(block, size(block_markers))];
    end

    if isempty(markers)
        return
    end
    subject_dir = fullfile(output_dir, subject);
    if ~isfolder(subject_dir)
        mkdir(subject_dir);
    end
    output_file = fullfile(subject_dir, 'EMG_preproc.mat');
    save(output_file, 'MATclass', 'MATclass_env', 'markers', 'trial_blocks', 'Fs', '-v7');
    fprintf('%s, %d epoche salvate in %s\n', subject, numel(markers), output_file);
end

function [MATclass, MATclass_env, markers] = preproc_block(xdf_path, Fs)
    streams = load_xdf(xdf_path);
    stream_names = cellfun(@(stream) stream.info.name, streams, 'UniformOutput', false);
    i_emg = find(strcmp(stream_names, 'UB-2009.07.07'), 1);
    if isempty(i_emg) || isempty(streams{i_emg}.time_series)
        fprintf('Stream fEMG vuoto o assente in %s\n', xdf_path);
        MATclass = [];
        MATclass_env = [];
        markers = [];
        return
    end

    i_marker = find(strcmp(stream_names, 'Stringstream'), 1);
    emg_stream = streams{i_emg};
    cue_stream = streams{i_marker};
    clear streams
    emgtime = emg_stream.time_stamps;
    markertime = cue_stream.time_stamps;
    markers = reshape(str2double(cue_stream.time_series), 1, []);

    %% marker alignment
    inds = zeros(size(markertime));
    for i = 1:numel(markertime)
        [~, inds(i)] = min(abs(emgtime - markertime(i)));
    end

    %% filtering
    if Fs == 512
        [b, a] = butter(4, 20/(Fs/2), 'high');
    else
        [b, a] = butter(4, [20 400]/(Fs/2), 'bandpass');
    end
    emg = filtfilt(b, a, double(emg_stream.time_series.'));
    emg = remove50(emg, Fs).';

    %% calculate envelope
    emg_env = zeros(size(emg));
    for m = 1:8
        emg(m,:) = emg(m,:) - mean(emg(m,:));
        [emg_env(m,:), ~] = envelope(emg(m,:), floor(0.1*Fs), 'rms');
    end

    %% extract epochs around the cue
    MATclass = zeros(8, 4*Fs+1, numel(markers));
    MATclass_env = zeros(size(MATclass));
    for j = 1:numel(markers)
        samples = inds(j)-2*Fs:inds(j)+2*Fs;
        MATclass(:,:,j) = emg(:,samples);
        MATclass_env(:,:,j) = emg_env(:,samples);
    end

    %% normalizing
    MATclass = MATclass ./ max(MATclass(:,:), [], 2);
    MATclass_env = MATclass_env ./ max(MATclass_env(:,:), [], 2);

    %% removing offset/noise floor
    MATclass_env = MATclass_env - min(MATclass_env, [], 2);
end
