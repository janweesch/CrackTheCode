# CrackTheCode
Crack the Code against the computer or 2vs2



Questions:
    why does __name__=='__main' not work? (maybe no module...????)
    add code_length if necessary


Problems with BinarySearch:
    000a000 b:3
    bbba000 match==2
    b00a000 match==0
    -> Infer: 0bba000
    
    000a000 b:3
    bbba000 match==1
    b00a000 match == 1

    next_guess: only take in account 
    b00abbb because of match==1 before
    
    