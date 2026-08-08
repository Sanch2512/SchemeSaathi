# SchemeSaathi Evaluation Report

## Summary

| Metric | Hits | Accuracy |
|---|---:|---:|
| Top-1 | 19/50 | 38.00% |
| Top-3 | 37/50 | 74.00% |
| Top-5 | 42/50 | 84.00% |

## Failed queries

A failure below means no expected scheme appeared in the top 3.

| ID | Language | Query | Expected IDs | Retrieved top-3 IDs | Top-5 hit |
|---:|---|---|---|---|---|
| 4 | en | I am the first person in my low-income family to attend college and need a scholarship. | csss-cus, bplscs | gpcs, presm, ssds | False |
| 6 | en | My daughter studies in class 9 in a rural school and needs support to continue her education. | nsigse | gkb, ehttg, eacvc | False |
| 10 | en | I am a disabled college student from a poor family looking for a higher-education scholarship. | post-dis, spmsd, asdaps | ssds, nos-swd, sdsspd | True |
| 21 | hi | mai kisan hu, do bacche hai, beej kharidne ke liye koi scheme batao | kcc, ky-smsp, feed-the-seed | asekkmbmtsny, cvsaakbamrsanklsay, nsauabdbrpshapy | False |
| 22 | hi | meri umar 52 saal hai, chhota kisan hu aur baarish se fasal kharab ho gayi | pmfby, jrfry | asekkmbmtsny, cvsaakbamrsanklsay, nsauabdbrpshapy | False |
| 23 | hi | मैं महिला किसान हूं और अपने खेत में सिंचाई की सुविधा लगवाना चाहती हूं। | pmksypdmc, aispmis, pm-kusum | mmksy, asdtpwff, cm-sky | True |
| 26 | hi | main 35 saal ki widow hu, meri do betiyan hain aur income ka koi source nahi hai | dwps, fapnw, fsdcwdw | cvsaakbamrsanklsay, mmvenay, mmmnssyhbocwwb | False |
| 29 | hi | मैं 40 प्रतिशत दिव्यांग हूं और मुझे व्हीलचेयर खरीदने के लिए मदद चाहिए। | sadppfaa, aladss, spaddap | pvcppd, fatpomo2t5ffttfc, ssmm | False |
| 35 | hi | main ST community ka 26 saal ka berozgar youth hu, self employment karna hai | vtcta, sui, pmegp, cm-swaniyojan-yojana | cvsaakbamrsanklsay, pmgdisha, ysrkn | True |
| 36 | hi | मैं अनुसूचित जाति का छात्र हूं और हॉस्टल व किताबों के खर्च के लिए मदद चाहिए। | pmssc, pmcssc, pmsscstb | pmssts, apmcy, vcy | True |
| 39 | hi | main registered labour hu, meri beti ki shaadi ke liye financial assistance chahiye | famtw, fafmftcwd | mmssy-hlwb, nskvmyhvphvbkpy, mkdmaeasybeaskm | False |
| 40 | hi | मैं 66 साल की विधवा हूं, पेंशन और इलाज के खर्च में सहायता चाहिए। | ignwps, dwps, nsap-ignoaps | faoapstbc, uwps, psw | False |
| 44 | mixed | Need government help for business, छोटा tailoring ka kaam start karna hai. | pmegp, sfasiis, sfasiss | kalia, mnmkvpsy, mkky | True |
