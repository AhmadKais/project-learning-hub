# The data the lessons draw from

`visualize.py` in every lesson reads its data from here, or straight from a project's `solution/data/` folder - so the
pictures always show the projects' real data, made by the projects' own code.

| File | What it is | Used by | Source and licence |
|---|---|---|---|
| `sms_spam.csv` | the SMS Spam Collection (5,574 messages, 747 spam) as `text,label` | 01, 03, 06, 07, 11, 14 | T. A. Almeida, J. M. Gómez Hidalgo, A. Yamakami, *Contributions to the study of SMS spam filtering*, ACM DocEng 2011, https://doi.org/10.24432/C5CC84 - CC BY 4.0 |
| `winequality-red.csv`, `winequality-white.csv` | the UCI Wine Quality dataset, unchanged | 02, 03, 05, 08, 15, 16, 17, 21, 24 | P. Cortez et al., *Modeling wine preferences by data mining from physicochemical properties*, Decision Support Systems 47(4), 2009, https://doi.org/10.24432/C56S3T - CC BY 4.0 |
| `12_PhishGuard/solution/data/phishing_urls.csv` | Liraz's URLs (read through her `FeatureExtractor`) | 12, 13, 18, 21 | see `12_PhishGuard/01_theory/02_data_and_domain_split.md` |
| `14_FaceID/solution/data/olivetti/faces.npz` | the Olivetti faces - **not in git**; FaceID's `download_data.py` fetches it | 08, 19, 24, 34 | AT&T Laboratories Cambridge |
| `resumes.csv`, `jobs.csv` | 200 **synthetic** CVs and 5 job adverts | the extra lessons 09, 10 | made by `tools/make_resume_data.py` (fixed seed) - no real person's CV |
| `sample_rooms.csv` | 24 invented hotel rooms on 4 floors | the extra lesson 28 | invented |

**Not in the repo:** the extra lessons 22 and 23 can also draw pictures from FER-2013 faces and a small trained network
(`fer2013/`, `_smallnet.pt`). FER-2013 (Goodfellow et al., 2013) may not be redistributed, so both are git-ignored. The
pictures already in those lessons stay; to redraw them, download FER-2013 from
https://www.kaggle.com/datasets/msambare/fer2013 and put its `train/` and `test/` folders in `fer2013/` here.
