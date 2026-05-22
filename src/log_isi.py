"""
File: log_isi.py
Author: Guy Matz
Email: gmatz@matz.org
Github: https://www.github.com/guymatz/
Description: LogISI Burst Detection Algorithm?  This Python implementation
    was translated from:
    https://github.com/ellesec/burstanalysis/blob/master/Burst_detection_methods/logisi_pasq_method.R
    The original may or may not be correct!
"""

import math


def logisi_pasq_method():
    # pylint: disable=all
    """
    description

    Args:
        arg1

    Returns:
        return description

    Raises:
    """


def _break_calc():
    # pylint: disable=all
    """
    description

    Args:
        arg1

    Returns:
        return description

    Raises:
    """


def _find_thresh(histogram: list[float], isi_threshold=100):
    # pylint: disable=all
    """
    description

    Args:
        arg1

    Returns:
        return description

    Raises:
    """


def _add_brs():
    # pylint: disable=all
    """
    Add burst-related spike to edges of bursts

    Args:
        bursts:
        brs:
        spike_train:

    Returns:
        return description

    Raises:
    """


def _get_peaks(
    histogram: list[float], pd: int = 2, threshold: float = 0, np=None
) -> list[dict[str, int], dict[str, float]]:
    """
    Finds peaks in logISI histogram

    Args:
        histogram: created by numpy.histogram
        pd: ??
        threshold: ??
        np: ??

    Returns:
        a list of dicts each containing peak and location (pks, locs)

    Raises:
    """
    # bins = list(range(0, math.ceil(spike_train[-1] / 100) * 100 + 1, 2000))

    m: int = 0
    j: int = 0

    DENSITY: list[float] = histogram[0]
    print(f"DENSITY: {DENSITY}")
    LEN_DENSITY: int = len(DENSITY)
    np: int = LEN_DENSITY if np is None else np

    peaks: list[float] = [math.nan] * len(DENSITY)
    locs: list[int] = [math.inf] * len(DENSITY)

    temp: list[int] = []
    aa: int = math.nan
    # breakpoint()
    while (j < LEN_DENSITY - 1) and (m < np):
        endl = max(0, j - pd)
        # breakpoint()
        # print(f"j: {j}, pd: {pd}, endl: {endl}, j-pd = {j-pd}")
        # print(f"locs[m] = {locs}")
        # print(f"J: {j} -> mpd: {locs[m]+pd}, l-1: {LEN_DENSITY-1}, m: {m}")
        if m > 0 and j < min(locs[m - 1] + pd, LEN_DENSITY - 1):
            j = min(locs[m - 1] + pd, LEN_DENSITY - 1)
            endl = j - pd
        endr = min(LEN_DENSITY, j + pd + 1)
        # initialize with zers
        temp = DENSITY[endl:endr].copy()
        print(f"{j+1}: {endl+1}, {endr}")
        aa = range(endl, endr).index(j)
        temp[aa] = -math.inf

        if pd > 1:
            idx1 = max(0, aa - 1)
            idx2 = min(aa + 2, len(temp))
            # https://docs.python.org/3/library/operator.html#operator.itemgetter
            # range_1_2 = itemgetter(slice(0, idx1+1), slice(idx2, len(temp)))
            # range_1_2_list = [x + threshold for x in sum(range_1_2(temp), [])]
            range_1_2_list = [x + threshold for x in temp[0 : idx1 + 1]]
            range_1_2_list.extend([x + threshold for x in temp[idx2 : len(temp)]])
            idx3 = max(0, aa)
            idx4 = min(aa + 2, len(temp))
            # print(f"aa: {aa} - IDX: {idx1} {idx2} {idx3} {idx4}")
            # range_3_4 = itemgetter(slice(idx3, idx4))
            # range_3_4_list = [x + threshold for x in range_3_4(temp)]
            range_3_4_list = [x + threshold for x in temp[idx3:idx4]]
            if (
                all(DENSITY[j] > x for x in range_1_2_list)
                and all(DENSITY[j] > x for x in range_3_4_list)
                and j > 0
                and j < LEN_DENSITY
            ):
                print("HERE")
                peaks[m] = DENSITY[j]
                locs[m] = j
                m = m + 1
            elif all(DENSITY[j] > (x + threshold) for x in temp):
                print("here")
                peaks[m] = DENSITY[j]
                locs[m] = j
                m = m + 1
        j += 1

    #  breakpoint()
    assert len(peaks) == len(locs)
    # The R implementation I am working with gives these results:
    # pks locs
    # 1 0.00002848937    2
    # 2 0.00002942090    5
    # 3 0.00002848937    8
    # 4 0.00002806241   13
    # 5 0.00002814004   16
    #
    # But When I json-encode the results from the implimentation I am working
    # from I get the following:
    #
    # toJSON(p)
    # [{"pks":0,"locs":2},{"pks":0,"locs":5},{"pks":0,"locs":8},
    # {"pks":0,"locs":13},{"pks":0,"locs":16}]
    #
    # So lets return the results in the JSON format
    # But first we convert numpy floats to regular floats
    peaks = [float(p) for p in peaks]
    results: list[dict[str, int], dict[str, float]] = [
        {"pks": peaks[n], "locs": locs[n]} for n in range(m)
    ]
    return results


def _find_bursts(
    spike_times: list[float], min_ibi: int, min_duration: int, min_spikes: int, isi_low: int
) -> list[list[float]]:
    """
    Find the bursts in a spike train using the log ISI method

    Args:
        spikes: list[float]
        min_ibi: Minimum Inter-burst interval
        min_duration: Minimum duratino for a burst
        min_spikes: Minimum required spikes for a burst
        isi_low: No idea

    Returns:
        bursts: list[list[float]] - matrix of bursts, mean_isi and SI

    Raises:
    """
    nspikes: int = len(spike_times)

    ## Create a temp array for the storage of the bursts.  Assume that
    ## it will not be longer than Nspikes/2 since we need at least two
    ## spikes to be in a burst.

    max_bursts: int = math.floor(nspikes / 2)
    columns: list[str] = ["beg", "end", "IBI"]
    bursts: list[list[int, int, float]] = []
    burst_num: int = 0  # current burst number

    ## Phase 1 -- burst detection. Each interspike interval of the data
    ## is compared with the threshold THRESHOLD. If the interval is greater
    ## than the threshold value, it can not be part of a burst; if the
    ## interval is smaller or equal to the threshold, the interval may be
    ## part of a burst.

    ## last_end is the time of the last spike in the previous burst.
    ## This is used to calculate the IBI.
    ## For the first burst, this is no previous IBI
    last_end: float = 0  # for first burst, there is no IBI.

    eps: float = 10 ** (-10)
    in_burst: bool = False

    next_isi: float = 0.0
    beg: int = 0
    end: int = 0
    res: list[int, int, float] = []
    ibi: float = 0
    for idx in range(1, len(spike_times)):
        next_isi = spike_times[idx] - spike_times[idx - 1]
        if in_burst:
            if (next_isi - isi_low) > eps:
                ## end of burst
                end = idx - 1
                in_burst = False

                ibi = spike_times[beg] - last_end
                last_end = spike_times[end]
                res = [beg, end, ibi]
                burst_num = burst_num + 1
                if burst_num > max_bursts:
                    raise ValueError("too many bursts!!!")
                bursts.append(res)
        else:
            ## not yet in burst.
            if (next_isi - isi_low) <= eps:
                ## Found the start of a new burst.
                beg = idx - 1
                in_burst = True

    ## At the end of the burst, check if we were in a burst when the
    ## train finished.
    if in_burst:
        end = nspikes
        ibi = spike_times[beg] - last_end
        res = [beg, end, ibi]
        burst_num = burst_num + 1
        if burst_num > max_bursts:
            raise ValueError("too many bursts!!!")
        bursts.append(res)

    ## Check if any bursts were found.
    if burst_num > 0:
        ## truncate to right length, as bursts will typically be very long.
        bursts = bursts[0:burst_num]
    else:
        ## no bursts were found, so return an empty structure.
        return []

    #    if debug:
    #        print("End of phase1\n")
    #        print(bursts)

    ## Phase 2 -- merging of bursts.    Here we see if any pair of bursts
    ## have an IBI less than MIN.IBI; if so, we then merge the bursts.
    ## We specifically need to check when say three bursts are merged
    ## into one.

    ibis: list[float] = [b[2] for b in bursts]
    merge_bursts: list[float] = [idx for idx, ibi in enumerate(ibis) if ibi < min_ibi]

    ## Merge bursts efficiently.    Work backwards through the list, and
    ## then delete the merged lines afterwards.    This works when we
    ## have say 3+ consecutive bursts that merge into one.

    # Burst: beg: 0, end: 1, IBI: 2
    for b in merge_bursts[::-1]:
        bursts[b - 1][1] = bursts[b][1]
        bursts[b][1] = math.nan  # not needed, but helpful.
    bursts = [x for idx, x in enumerate(bursts) if (idx + 1) not in merge_bursts]

    ## Phase 3 -- remove small bursts: less than min duration (MIN.DURN), or
    ## having too few spike_times (less than MIN.spike_times).
    ## In this phase we have the possibility of deleting all spike_times.

    ## num_s_in_b = number of spike_times in a burst.
    ## durartions = duration of burst.
    num_s_in_b = [x[1] - x[0] + 1 for x in bursts]
    durations = [spike_train[x][1] - spike_train[x][0] for x in bursts]
    bursts = cbind(bursts, num_s_in_b, durations)

    rejects = which((durations < min.durations) | (num_s_in_b < min.spike_times))


#    if (any(rejects)):
#        bursts = bursts[-rejects, , drop = False]
#
#    if (nrow(bursts) == 0):
#        ## All the bursts were removed during phase 3.
#        bursts = no.bursts
#    else:
#        ## Compute mean ISIS
#        len = bursts[, "end"] - bursts[, "beg"] + 1
#        durations = spike_times[bursts[, "end"]] - spike_times[bursts[, "beg"]]
#        mean.isis = durations / (len - 1)
#
#        ## Recompute IBI (only needed if phase 3 deleted some cells).
#        if (nrow(bursts) > 1):
#            ibi2 = c(NA, calc.ibi(spike_times, bursts))
#        else:
#            ibi2 = NA
#        bursts[, "IBI"] = ibi2
#
#        SI = rep(1, length(mean.isis))
#        bursts = cbind(bursts, mean.isis, SI)
#
#    ## End -- return burst structure.
#    bursts
