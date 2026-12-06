#!/usr/bin/env bash

# Convert SRA to aligned & sorted bam

# Set error handling options
set -o errexit
set -o pipefail
shopt -s inherit_errexit
# Cannot set nounset yet . . .
#
usage() {
  echo "Usage: $0 -a SRA_ACCESSION_NUMBER [ -s STARTING_POINT ] [ -n ]"
  echo "Default Starting Point: SRA"
  echo "-n for NON dry run"
  exit 1
}

# Default starting filetype
CURRENT="sra"
# We default to a dry-run
RUN="echo"
while getopts ":a:sn" o; do
  case "${o}" in
    a)
      SRA=${OPTARG}
      ;;
    s)
      CURRENT=${OPTARG}
      ;;
    n)
      RUN=""
      ;;
    *)
      usage
      ;;
  esac
done

if [ -z $SRA ]; then
  usage
fi

# Now we can set nounset
set -o nounset

RUN="echo"

echo "Processing $SRA starting at ${CURRENT}"
while [[ $CURRENT != "" ]]; do
  echo "Working on $CURRENT"
  case "$CURRENT" in
    "sra")
      echo "Download accession data & convert to bam"
      ${RUN} sam-dump -u ${SRA} | ${RUN} samtools view -b -o ${SRA}.bam
      CURRENT="hifi_reads.bam"
      echo "${CURRENT}"
      continue
      ;;
    "hifi_reads.bam")
      echo "State HiFi reads & index"
      ${RUN} pbindex ${SRA}.bam
      CURRENT="skera.bam"
      echo "${CURRENT}"
      continue
      ;;
    "skera.bam")
      echo "Split multiplex reads"
      ${RUN} skera split --kinnex ${SRA}.${CURRENT}
      CURRENT="fl.bam"
      echo "${CURRENT}"
      continue
      ;;
    "fl.bam")
      echo "Trim primers, orient 5' -> 3'"
      ${RUN} lima --isoseq ${SRA}.${CURRENT}
      CURRENT="flnc.bam"
      echo "${CURRENT}"
      continue
      ;;
    "flnc.bam")
      echo "Trim poly(A), drop concatemers"
      ${RUN} isoseq refine --require-polya ${SRA}.${CURRENT}
      CURRENT="merged.flnc.bam"
      echo "${CURRENT}"
      continue
      ;;
    "merged.flnc.bam")
      echo "Pool SMRT cells per sample"
      ${RUN} samtools merge ${SRA}.${CURRENT}
      CURRENT=""
      echo "${CURRENT}"
      continue
      ;;
    "merged.flnc.bam")
      echo "Align to GRCh38, sort & Index"
      ${RUN} pbmm2 --preset ISOSEQ --unmapped ${SRA}.${CURRENT}
      CURRENT="aligned.sorted.bam"
      echo "${CURRENT}"
      continue
      ;;
    "aligned.sorted.bam")
      echo "Quantify splice junction combinations"
      ${RUN} isoseq collapse ${SRA}.${CURRENT}
      CURRENT="collapsed.gff"
      echo "${CURRENT}"
      continue
      ;;
    "collapsed.gff")
      echo "Quantify by gene & known/novel isoform"
      ${RUN} pigeon prepare ${SRA}.${CURRENT}
      CURRENT="classification.txt"
      echo "${CURRENT}"
      continue
      ;;
    "classification.txt")
      echo "Score each isoform"
      ${RUN} sqanti3_filter ml ${SRA}.${CURRENT}
      CURRENT="classification.txt"
      echo "${CURRENT}"
      continue
      ;;

  esac
done
