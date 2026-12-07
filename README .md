# 3D Geometry & Rotational Matrices in Aerospace Navigation

A Python simulation for our project. Move Roll (φ), Pitch (θ) and Yaw (ψ).
Python builds Rx, Ry and Rz, multiplies them as **R = Rz·Rx·Ry** (the same order
as our gimbal: Yaw outer, Roll middle, Pitch inner) and calculates **V′ = R·V**.
It also shows the new position **P′ = P + d·V′** and why the order of rotation matters.

## Files
| File | What it does |
|---|---|
| `navigation_math.py` | All the maths (NumPy). Can also run alone in the terminal. |
| `app.py` | Flask website that sends the angles to the maths and returns the answers |
| `templates/index.html` | The page: intro, concepts, IMU/INS, 3D gimbal, worked example, gimbal lock, applications, footer |
| `templates/reviews.html` | Private page listing visitor reviews |
| `storage.py` | Saves likes and reviews (database online, `data.db` on the laptop) |
| `static/` | three.js for the 3D view (included, so it works without internet on the laptop) |
| `make_qr.py` | Makes a printable QR code for your website link |
| `requirements.txt`, `render.yaml` | For putting it online on Render |

## A. Run it on the laptop
```
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000.
Phones on the **same Wi-Fi** can open the second link it prints (`http://192.168.x.x:5000`).

No-website backup: `python navigation_math.py` asks for the angles in the terminal.

## B. Put it online so anyone can scan the QR code (free, Render)
1. Create a new GitHub repository and upload **all** these files and folders, keeping the same structure.
2. On https://render.com choose **New → Web Service** and pick the repository.
3. Settings: Runtime **Python 3**. Build command `pip install -r requirements.txt`. Start command `gunicorn app:app`. Instance **Free**.
4. Click **Deploy**. You get a link like `https://aerospace-navigation.onrender.com`.
5. Make the QR code:
   ```
   python make_qr.py https://aerospace-navigation.onrender.com
   ```
   Print `qr_code.png` and put it next to the model.

**Exhibition tip:** the free Render plan goes to sleep after about 15 minutes with no visitors,
and the first visitor then waits about a minute. Open the link yourself a few minutes
before judging starts, and the page will say "Waking up…" while it loads.

## C. Likes and reviews (footer)
Render's free plan wipes saved files whenever the site sleeps or redeploys, so likes and
reviews need a free database to stay saved:
1. Make a free account at https://neon.tech and create a project. Copy its **connection string**
   (it starts with `postgresql://`).
2. On Render open your web service, then **Environment → Add Environment Variable**:
   * `DATABASE_URL` = the Neon connection string
   * `ADMIN_KEY` = any secret word you choose (for reading reviews)
3. Save. Render redeploys automatically.
4. Read all reviews at `https://your-app-name.onrender.com/reviews?key=YOUR_ADMIN_KEY`.
   Reviews are not shown publicly, so nobody can post something rude on your page.

On the laptop (no DATABASE_URL), likes and reviews are saved in `data.db` in this folder.

## Check values (from our script)
* Yaw 90°: V = [1,0,0] becomes V′ = [0,1,0]
* Worked example (roll −15°, pitch 10°, yaw −30°): V′ = [0.830, −0.531, −0.168], heading 327.4°, climb 9.7°
* A(0,0,0) to B(1000,0,−100): pitch 5.71°, distance 1004.99 m gives P′ = (1000, 0, −100)
