# SchemeSaathi Evaluation Report

## Summary

| Metric | Hits | Accuracy |
|---|---:|---:|
| Top-1 | 11/50 | 22.00% |
| Top-3 | 15/50 | 30.00% |
| Top-5 | 17/50 | 34.00% |

## Failed queries

A failure below means no expected scheme appeared in the top 3.

| ID | Language | Query | Expected IDs | Retrieved top-3 IDs | Top-5 hit |
|---:|---|---|---|---|---|
| 1 | en | I am a 38-year-old small farmer with two children and need financial help to buy seeds. | kcc, ky-smsp, feed-the-seed | spfasae, ota-sfi, ifsifnta | False |
| 2 | en | I cultivate rented land and my crop was damaged by floods. Is there any relief for me? | pmfby, jrfry, kiay, brfsy | rdnccff-sw, ncrfs, mksy | True |
| 4 | en | I am the first person in my low-income family to attend college and need a scholarship. | csss-cus, bplscs | presm, mcm-min, eacwhf-kerala | False |
| 5 | en | I am a 19-year-old SC engineering student who needs help with tuition and hostel fees. | pmssc, pmcssc, fascssmedcpei, pmsfss | pmavssspc, scafe, faphfts | False |
| 10 | en | I am a disabled college student from a poor family looking for a higher-education scholarship. | post-dis, spmsd, asdaps | sdas, ssds, tce-swd | False |
| 11 | en | I am a woman who wants to start a small food-processing business and need an affordable loan. | pmfmpe, nssw, mmuy, dccbfwe | slswe, wses, sesnvmly | False |
| 12 | en | I am a traditional artisan and need credit to purchase better tools and equipment. | pmv, cccsaw | gptbbocwwb, gpt-hbocwwb, atesgephmesthrt3 | False |
| 13 | en | I am pregnant with my first child and need maternity and nutrition support because our income is low. | pmmvy, jssk, mmpyu | k-pudu, gfapscplw, mbsbbocwwb | False |
| 15 | en | I am a 27-year-old ST applicant from a forest village and want training to become self-employed. | vtcta, sui, pmegp, svby, stptc | mupssee, cmses, vt-pudu | False |
| 17 | en | I am an unemployed rural youth and want a loan to start my own small enterprise. | pmegp, uyegp, dlbe, stls | mkuy, sesnvmly, mupsese | False |
| 18 | en | I am a 65-year-old small farmer with no retirement income and want a pension. | kpy, slesvkspy | ioap, dalps, oapsucmupt | True |
| 21 | hi | mai kisan hu, do bacche hai, beej kharidne ke liye koi scheme batao | kcc, ky-smsp, feed-the-seed | mbvs, scbdaep, mkusy | False |
| 22 | hi | meri umar 52 saal hai, chhota kisan hu aur baarish se fasal kharab ho gayi | pmfby, jrfry | nsokkdaskmkdmaearby, nvpy, mbp | False |
| 23 | hi | मैं महिला किसान हूं और अपने खेत में सिंचाई की सुविधा लगवाना चाहती हूं। | pmksypdmc, aispmis, pm-kusum | ksych, ifsifnta, ifspeta | False |
| 24 | hi | main SC category ka class 12 pass student hu, college scholarship chahiye | pmssc, pmcssc, pmsfss | tce-sc, sgscs, ssscsss | False |
| 26 | hi | main 35 saal ki widow hu, meri do betiyan hain aur income ka koi source nahi hai | dwps, fapnw, fsdcwdw | mkdmaeasybeaskm, cmcalss, fambbocwwb | False |
| 27 | hi | मैं विधवा हूं, आमदनी नहीं है और रहने के लिए पक्का घर भी नहीं है। | dwps, pmay-g | mmvenay, wdenp, dbjrlcwscs | False |
| 29 | hi | मैं 40 प्रतिशत दिव्यांग हूं और मुझे व्हीलचेयर खरीदने के लिए मदद चाहिए। | sadppfaa, aladss, spaddap | apafale, pvcppd, rtfd | False |
| 30 | hi | main disabled graduate hu, job ke liye skill training chahiye | nap-sdp, ueeupwd, himayat | kvy, sdtm, kssugbocwwb | False |
| 31 | hi | मैं गर्भवती हूं, यह मेरा पहला बच्चा है और परिवार की आय बहुत कम है। | pmmvy, jssk, mmus | mbsbbocwwb, gfapscplw, gifogc-fp | False |
| 32 | hi | main construction worker hu aur pregnant hu, delivery ke time financial help chahiye | mafcws, mafcw | fandsd, famcw, mbdakbocwwb | False |
| 33 | hi | meri chhoti kirana shop hai, business badhane ke liye sasta loan chahiye | dlbe, mapvuy | cmrpvls, ssboscbpbs, ipsfsafmit | False |
| 35 | hi | main ST community ka 26 saal ka berozgar youth hu, self employment karna hai | vtcta, sui, pmegp, cm-swaniyojan-yojana | prerana, mnssby, mupssee | False |
| 36 | hi | मैं अनुसूचित जाति का छात्र हूं और हॉस्टल व किताबों के खर्च के लिए मदद चाहिए। | pmssc, pmcssc, pmsscstb | scbshas, majeajcay, faphfts | False |
| 37 | hi | ITI complete kiya hai lekin job nahi mil rahi, koi skill ya employment scheme batao | pmkvy-stt, msme-stes, himayat, sjkvy, skaaeti | suvesfwpbocwwb, suvesfwcpbocwwb, egsdcppbocwwb | False |
| 39 | hi | main registered labour hu, meri beti ki shaadi ke liye financial assistance chahiye | famtw, fafmftcwd | fandsd, fawvpmdc-hlwb, mkdmaeasybeaskm | False |
| 40 | hi | मैं 66 साल की विधवा हूं, पेंशन और इलाज के खर्च में सहायता चाहिए। | ignwps, dwps, nsap-ignoaps | faoapstbc, gfaffeoadp, psw | False |
| 41 | mixed | My father is a small farmer aur mujhe college ki scholarship chahiye. | csss-cus, bplscs, sasbma | mcms-ugsvb-aass, apmsspeuo, mcm-min | False |
| 42 | mixed | I am 29, दिव्यांग हूं, aur mujhe job ya training support chahiye. | nap-sdp, ueeupwd, himayat, sjkvy, mmsy-j | bbtbdftwodap, ftthip, sahayta | False |
| 43 | mixed | Meri wife pregnant hai, first baby hai, and our family income is very low. | pmmvy, mmsspsy | eacwhf-kerala, pmay-u, fapsrd | False |
| 44 | mixed | Need government help for business, छोटा tailoring ka kaam start karna hai. | pmegp, sfasiis, sfasiss | fasuseiahsri-mp, asha, wses | False |
| 45 | mixed | हम ST family se hain and our daughter needs support after class 10. | post-st, mmspy, eatt10t12s | pre-st, sgscs, sgstsc9t10 | False |
| 47 | mixed | Crop kharab ho gayi after heavy rain, what government support can I get? | pmfby, jrfry, kiay | mksy, brfsy, km | False |
| 49 | mixed | No job after graduation, koi training ya loan scheme available hai? | pmkvy-stt, pmegp, ueas, tlsbc | cmses, els, mnssby | False |
| 50 | mixed | हम गरीब family hain aur पक्का घर नहीं है, any housing help? | pmay-g, nhs-west-bengal, bay, mabay, aay, glbngs | pmay-u, ha, swsp | False |
