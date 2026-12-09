# finexplorer: setup (ek baar, ~30 minute)

Sanatan jaisa hi system: Google Sheet mein content, GitHub video banata hai, Google Drive mein save hota hai, YouTube par
Slot ke time par apne aap scheduled upload. Farak: English awaaz (offline, free), koi Sarvam ya AI image key nahi.
Roz 1 video, 90-120 second, animated charts aur diagrams ke saath.

> Secrets (keys, tokens) kabhi chat mein ya repo ki files mein mat daalna. Sirf GitHub Secrets ya Sheet ke Settings tab mein.

## Step 1: Nayi GitHub repo
1. github.com → New repository → naam `finexplorer` → Create.
2. Zip unzip karo. Repo main page → **Add file → Upload files** → ye folders aur files drag karo:
   `content`, `engine`, `tools`, `assets`, `apps_script`, `data`, `docs`, `requirements.txt`, `README.md`, `SETUP.md` → Commit.
3. Workflow file alag se: **Add file → Create new file** → naam `.github/workflows/fx-render.yml` →
   zip ke andar `.github/workflows/fx-render.yml` ka content paste → Commit.

## Step 2: Google Sheet + app
1. `finexplorer_Google_Sheet.xlsx` ko Drive mein upload → kholo → **File → Save as Google Sheets**.
2. Extensions → Apps Script → `Code.gs` paste. **+ → HTML** → naam `Index` → `Index.html` paste. Save.
3. Project ka naam upar se badal kar **finexplorer** rakho (baad mein pehchanne mein aasaani).
4. Function `setup` → **Run** → Allow.
5. Settings tab: `APP_PIN` mein apna PIN (1234 nahi).
6. **Deploy → New deployment → Web app** (Execute as: Me, Access: Anyone) → `/exec` URL = aapka app link.

## Step 3: GitHub secrets (sirf 2)
Repo → Settings → Secrets and variables → Actions:
| Name | Value |
|---|---|
| `APPS_SCRIPT_URL` | Step 2 ka `/exec` URL |
| `APPS_SCRIPT_KEY` | Settings tab ka `API_KEY` |

## Step 4: YouTube (sahi channel par)
Wahi Google Cloud project aur client use hoga jo Sanatan ke liye banaya tha.
1. Apps Script mein `youtubeSetupInfo` → Run → Log ka `.../usercallback` address copy.
2. console.cloud.google.com → (wahi project) → Google Auth Platform → **Clients** → apna client kholo →
   **Authorized redirect URIs → + Add URI** → address paste → **Save**.
3. Usi client ka **Client ID** aur **Client secret** is Sheet ki Settings mein `YT_CLIENT_ID`, `YT_CLIENT_SECRET` mein.
4. Apps Script → `connectYoutube` → Run → Log ki link kholo → Gmail chuno → **finexplorer channel** chuno → Allow.
5. Page par: **Connected. Uploads go to: finexplorer**. Phir `checkYoutubeChannel` Run → `OK`.
6. Settings `YT_AUTO_UPLOAD` = TRUE (pehle se hai). Har ready video Slot ke time par public hone ke liye schedule hoga.

## Step 5: Generate now button (optional)
Fine-grained token (sirf `finexplorer` repo, Actions: Read and write) → Settings `GITHUB_REPO` = `aapka-username/finexplorer`, `GITHUB_TOKEN` = token.

## Step 6: Pehla test
Actions → **finexplorer render** → Run workflow → ids: `FX-001` → Run. ~6-8 minute.
Sheet mein Status **READY**, YouTube Studio mein video **Scheduled**.

## Roz kya hota hai
- GitHub din mein 3 baar chalta hai aur aaj + kal ka video bana deta hai.
- YouTube par Slot (default 19:30 IST) par video public hota hai. Aapko kuch nahi karna.
- Instagram ke liye chaho to app se download karke post karo.

## Content badalna
- Hari cells: Date, Slot, Topic, Title, Hook, Script, Visuals, Takeaway, Source.
- **Script** mein har line ek vakya. **Visuals** mein har script line ke liye ek visual, usi order mein
  (list Visuals header ke note mein hai, jaise `chain:5`, `candles:range`, `tx:Alice>Bob:0.1 BTC`).
- Video ban chuka ho aur script badli → app mein **Make it again**.
- Awaaz: Settings `VOICE` (am_michael, am_adam, bm_george, af_heart ...) aur `VOICE_SPEED`.

## Dhyan rahe
Har video ke end mein "education, not financial advice" bola jata hai aur description mein bhi likha hai.
Scripts mein price prediction ya "buy now" jaisi baat nahi hai; QC aisi lines ko rok deta hai.
