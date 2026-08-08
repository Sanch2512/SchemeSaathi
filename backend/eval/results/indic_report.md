# SchemeSaathi Evaluation Report

## Summary

| Metric | Hits | Accuracy |
|---|---:|---:|
| Top-1 | 7/50 | 14.00% |
| Top-3 | 14/50 | 28.00% |
| Top-5 | 16/50 | 32.00% |

## Failed queries

A failure below means no expected scheme appeared in the top 3.

| ID | Language | Query | Expected IDs | Retrieved top-3 IDs | Top-5 hit |
|---:|---|---|---|---|---|
| 1 | en | I am a 38-year-old small farmer with two children and need financial help to buy seeds. | kcc, ky-smsp, feed-the-seed | fbs, pcardmi, rtftsccw | False |
| 3 | en | I am a woman farmer from a low-income family and want help installing drip irrigation. | pmksypdmc, aispmis | pcardmi, fbs, mtamsy | False |
| 4 | en | I am the first person in my low-income family to attend college and need a scholarship. | csss-cus, bplscs | ehttg, sosfss, sssbmbcascvssvs | False |
| 5 | en | I am a 19-year-old SC engineering student who needs help with tuition and hostel fees. | pmssc, pmcssc, fascssmedcpei, pmsfss | fatlclnbsmec, stiti, faptchbocwwb | False |
| 6 | en | My daughter studies in class 9 in a rural school and needs support to continue her education. | nsigse | gkb, uascs, rgis | False |
| 7 | en | I am a 42-year-old widow with two school-going daughters and no regular income. | ignwps, dwps | ignwpstn, ignwpsb, gsfmoddw | False |
| 8 | en | I am 68 years old, have no pension, and need monthly financial support. | nsap-ignoaps, psoap, oap, ops, oadp | igndpsm, dpyup, igoapsm | False |
| 9 | en | I am 25 with a 60 percent locomotor disability and need an assistive device. | sadppfaa, aladss, spaddap | tecis, fahmhawd-hlwb, dphpbocwwb | False |
| 10 | en | I am a disabled college student from a poor family looking for a higher-education scholarship. | post-dis, spmsd, asdaps | dssmp, saviiisbwodap, sgssds | False |
| 12 | en | I am a traditional artisan and need credit to purchase better tools and equipment. | pmv, cccsaw | tpgftcw, stkk, gpwtobocwwb | False |
| 14 | en | I am a pregnant registered construction worker and cannot earn during the final months of pregnancy. | mafcws, mafcw | mbsbbocwwb, pbsbbocwwb, mbffwjkbocwwb | False |
| 15 | en | I am a 27-year-old ST applicant from a forest village and want training to become self-employed. | vtcta, sui, pmegp, svby, stptc | vtvscsgit, sdt-90drsdtp, wses | True |
| 17 | en | I am an unemployed rural youth and want a loan to start my own small enterprise. | pmegp, uyegp, dlbe, stls | wses, fadse, fasetdp | False |
| 18 | en | I am a 65-year-old small farmer with no retirement income and want a pension. | kpy, slesvkspy | isssoap, mvpy-bihar, igoapsm | False |
| 19 | en | We have a newborn girl and want a savings or financial-support scheme for her future education. | lbs, bnlbks, cmkuy, fagcaha18, bsy-pudu | sag, rgis, cmgcpsi | False |
| 21 | hi | mai kisan hu, do bacche hai, beej kharidne ke liye koi scheme batao | kcc, ky-smsp, feed-the-seed | cvyb, sdgtbpcccc, fds | False |
| 22 | hi | meri umar 52 saal hai, chhota kisan hu aur baarish se fasal kharab ho gayi | pmfby, jrfry | sams, mns, cmfm | False |
| 23 | hi | मैं महिला किसान हूं और अपने खेत में सिंचाई की सुविधा लगवाना चाहती हूं। | pmksypdmc, aispmis, pm-kusum | mmksy, wses, iatc | False |
| 24 | hi | main SC category ka class 12 pass student hu, college scholarship chahiye | pmssc, pmcssc, pmsfss | tce-sc, bsepec-caf, rcsmms | False |
| 26 | hi | main 35 saal ki widow hu, meri do betiyan hain aur income ka koi source nahi hai | dwps, fapnw, fsdcwdw | mmky, wdenp, ignwpschh | False |
| 27 | hi | मैं विधवा हूं, आमदनी नहीं है और रहने के लिए पक्का घर भी नहीं है। | dwps, pmay-g | ddaps, psfdt, mmvsksy | False |
| 29 | hi | मैं 40 प्रतिशत दिव्यांग हूं और मुझे व्हीलचेयर खरीदने के लिए मदद चाहिए। | sadppfaa, aladss, spaddap | fasetdp, dssmp, sdyp | False |
| 30 | hi | main disabled graduate hu, job ke liye skill training chahiye | nap-sdp, ueeupwd, himayat | svby, uatdap, wbmwwsad | False |
| 31 | hi | मैं गर्भवती हूं, यह मेरा पहला बच्चा है और परिवार की आय बहुत कम है। | pmmvy, jssk, mmus | cmgcpsii, cmgcpsi, catn | False |
| 32 | hi | main construction worker hu aur pregnant hu, delivery ke time financial help chahiye | mafcws, mafcw | mbttfb, sfmb, masgbocwwb | False |
| 33 | hi | meri chhoti kirana shop hai, business badhane ke liye sasta loan chahiye | dlbe, mapvuy | dccbfwe, slswe, ssboscbpbs | False |
| 35 | hi | main ST community ka 26 saal ka berozgar youth hu, self employment karna hai | vtcta, sui, pmegp, cm-swaniyojan-yojana | jsmlsrs, svby, wses | False |
| 36 | hi | मैं अनुसूचित जाति का छात्र हूं और हॉस्टल व किताबों के खर्च के लिए मदद चाहिए। | pmssc, pmcssc, pmsscstb | csc, absy, bsccs | False |
| 38 | hi | हमारी बेटी अभी पैदा हुई है, उसकी पढ़ाई और भविष्य के लिए बचत योजना चाहिए। | lbs, bnlbks, cmkuy, fagcaha18, bsy-pudu, tsigc, ngy | vidya, kspyscg, edssgc | False |
| 39 | hi | main registered labour hu, meri beti ki shaadi ke liye financial assistance chahiye | famtw, fafmftcwd | marriage-of-daughter-of-sc-widow, masmpbocwwb, maobocwwb | False |
| 40 | hi | मैं 66 साल की विधवा हूं, पेंशन और इलाज के खर्च में सहायता चाहिए। | ignwps, dwps, nsap-ignoaps | faoapstbc, ignoapsb, ptwadwc | False |
| 42 | mixed | I am 29, दिव्यांग हूं, aur mujhe job ya training support chahiye. | nap-sdp, ueeupwd, himayat, sjkvy, mmsy-j | psfdt, sdt-90drsdtp, uatdap | False |
| 43 | mixed | Meri wife pregnant hai, first baby hai, and our family income is very low. | pmmvy, mmsspsy | mkaps, cmgcpsii, cmgcpsi | False |
| 44 | mixed | Need government help for business, छोटा tailoring ka kaam start karna hai. | pmegp, sfasiis, sfasiss | aksmsy, wses, dsmfc | False |
| 49 | mixed | No job after graduation, koi training ya loan scheme available hai? | pmkvy-stt, pmegp, ueas, tlsbc | ueastn, kvy, feotteuyobcamc | False |
| 50 | mixed | हम गरीब family hain aur पक्का घर नहीं है, any housing help? | pmay-g, nhs-west-bengal, bay, mabay, aay, glbngs | iofhs, mmvsksy, mgawb | True |
