set -eu
cd 补交
for n in 04 08 09; do
  pdfinfo "$n"*.pdf | grep -E 'Pages|Page size|File size'
  pdftoppm -scale-to 480 -png "$n"*.pdf "preview-$n"
done
ls -lh *.pdf
