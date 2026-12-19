# The data the lessons draw from

`visualize.py` in every lesson reads its data from here (PhishGuard's URLs are read from `12_PhishGuard/solution/data/`).

| File | What it is | Source and licence |
|---|---|---|
| `sms_spam.csv` | the SMS Spam Collection (5,574 messages, 747 spam) as `text,label` | T. A. Almeida, J. M. Gómez Hidalgo, A. Yamakami, *Contributions to the study of SMS spam filtering*, ACM DocEng 2011, https://doi.org/10.24432/C5CC84 - CC BY 4.0 |
| `winequality-red.csv`, `winequality-white.csv` | the UCI Wine Quality dataset, unchanged | P. Cortez et al., *Modeling wine preferences by data mining from physicochemical properties*, Decision Support Systems 47(4), 2009, https://doi.org/10.24432/C56S3T - CC BY 4.0 |
| `resumes.csv`, `jobs.csv` | 200 **synthetic** CVs and 5 job adverts with their relevant CVs | made by `tools/make_resume_data.py` (fixed seed) - no real person's CV |
| `sample_rooms.csv` | 24 invented hotel rooms on 4 floors | invented |

**Not in the repo:** lessons 19, 22, 23 and 24 can also draw pictures from FER-2013 faces and a small trained network
(`fer2013/`, `_smallnet.pt`). FER-2013 (Goodfellow et al., 2013) may not be redistributed, so both are git-ignored. The
pictures already in the lessons stay; to redraw them, download FER-2013 from
https://www.kaggle.com/datasets/msambare/fer2013 and put its `train/` and `test/` folders in `fer2013/` here.
