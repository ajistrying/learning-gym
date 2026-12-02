noisy > ~/both.txt 2>&1
noisy > ~/out.txt 2> ~/err.txt
echo $? > ~/exit.txt
