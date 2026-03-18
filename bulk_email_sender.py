import base64
import csv
import time
import os
import pickle
import random
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def authenticate():
    creds = None
    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open("token.pickle", "wb") as token:
            pickle.dump(creds, token)
    service = build("gmail", "v1", credentials=creds)
    return service

def create_message(sender, to, subject, body, attachments):
    message = MIMEMultipart()
    message["from"] = sender
    message["to"] = to
    message["subject"] = subject
    message.attach(MIMEText(body, "plain"))
    for attachment in attachments:
        with open(attachment, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f'attachment; filename="{os.path.basename(attachment)}"'
        )
        message.attach(part)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {"raw": raw}

def send_with_backoff(service, message, name, email, max_retries=6):
    """Send email with exponential backoff on 429 rate limit errors."""
    delay = 60  # start with 60s
    for attempt in range(1, max_retries + 1):
        try:
            service.users().messages().send(userId="me", body=message).execute()
            return True
        except Exception as e:
            if '429' in str(e):
                print(f"✗  Rate limited for {name} ({email}). "
                      f"Attempt {attempt}/{max_retries}. Waiting {delay}s...")
                time.sleep(delay)
                delay = min(delay * 2, 600)  # double each time, cap at 10 min
            else:
                raise e
    print(f"✗  Gave up on {name} ({email}) after {max_retries} retries.")
    return False

def load_sent_log(log_file):
    sent = set()
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            for line in f:
                sent.add(line.strip())
    return sent

def log_sent(log_file, email):
    with open(log_file, "a") as f:
        f.write(email + "\n")

# ─── CONFIG ───────────────────────────────────────────────────────────────────
SENDER_EMAIL = "pkhandare0804@gmail.com"
ATTACHMENT_1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Prajwal Khandare.pdf")
ATTACHMENT_2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Sumedh Gaikwad.pdf")
LOG_FILE     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sent_log.txt")
CSV_FILE     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "professors.csv")
# ──────────────────────────────────────────────────────────────────────────────

attachments = [ATTACHMENT_1]
if os.path.exists(ATTACHMENT_2):
    attachments.append(ATTACHMENT_2)

personalized = {
    "ssk@nitt.edu":          "Your research in Network Security, Distributed Systems, and Wireless Sensor Networks closely aligns with our hands-on AWS cloud experience and interest in building secure, scalable networked systems.",
    "nrs@nitt.edu":          "Your work on Computer Architecture, Digital Systems, and Embedded Systems aligns with our interest in understanding the hardware foundations that underpin the software systems we build.",
    "mala@nitt.edu":         "Your research in Parallel Algorithms, Computer Networks, and Computer Architecture aligns with our interest in building efficient and scalable computing systems.",
    "msb@nitt.edu":          "Your work on Distributed Systems, Cloud Computing, and Grid Computing directly aligns with our hands-on AWS cloud experience and interest in scalable distributed architectures.",
    "leela@nitt.edu":        "Your research in Fault Tolerant Computing, Cryptography, and Network Security aligns with our interest in building secure and reliable software systems.",
    "srajeswari@nitt.edu":   "Your work on Natural Language Processing, Machine Learning, Deep Learning, and Cloud Computing directly aligns with our AWS experience and growing interest in building intelligent language-aware applications.",
    "kunwar@nitt.edu":       "Your research in Cryptology, Algorithms, and Graph Theory aligns with our interest in strengthening our theoretical foundations in security and algorithm design.",
    "sivas@nitt.edu":        "Your work on Data Warehousing, Big Data Analytics, Web Technology, and Database Management directly aligns with our web development experience and interest in data-driven systems.",
    "sridevi@nitt.edu":      "Your research in Computer Vision, Image Processing, Machine Learning, and Deep Learning closely aligns with our growing interest in applying intelligent visual methods to real-world problems.",
    "brindham@nitt.edu":     "Your work on Database Management Systems, Image Security, and Information Security aligns with our interest in building secure, data-driven web applications.",
    "nithya@nitt.edu":       "Your research in Wireless Sensor Networks, Network Security, and Machine Learning closely aligns with our AWS cloud experience and interest in building secure, connected systems.",
    "jnirmala@nitt.edu":     "Your work on Cloud Computing, Computer Architecture, and Data Mining aligns with our hands-on AWS experience and interest in scalable, data-driven cloud systems.",
    "mohan@nitt.edu":        "Your research in Software Engineering, Distributed Systems, and Data Structures & Algorithms aligns with our interest in building robust, well-engineered software systems.",
    "sameedha@nitt.edu":     "Your work on Computer System Architecture, Embedded Systems, and Real-Time Systems aligns with our interest in understanding the low-level foundations of the systems we build.",
    "vijayan@nitt.edu":      "Your research in Semantic Web, Web Mining, Machine Learning, NLP, and Deep Learning directly aligns with our web development background and growing interest in intelligent web applications.",
    "balakrishnan@nitt.edu": "Your work on Information Security, Network Security, and Machine Learning closely aligns with our AWS cloud experience and interest in building secure, intelligent systems.",
    "sitara@nitt.edu":       "Your research interests in computer science align with our interest in building intelligent and data-driven software applications.",
    "pavan@nitt.edu":        "Your research interests align with our interest in developing scalable, intelligent software systems with real-world impact.",
    "oswald@nitt.edu":       "Your research interests align with our interest in building efficient and reliable software systems.",
    "usha@nitt.edu":         "Your research interests align with our interest in developing intelligent and data-driven computing solutions.",
    "jchandrapriya@nitt.edu":"Your research interests align with our interest in building intelligent, data-driven applications and systems.",
    "ppriyanka@nitt.edu":    "Your research interests align with our interest in applying computational and data-driven methods to solve real-world problems.",
    "satviv@nitt.edu":       "Your research interests align with our growing interest in intelligent systems and data-driven computing.",
}

subject = "Research Intern Application – Third-Year CS Students (AWS + Web Dev) | SPPU Pune"

service = authenticate()
sent_log = load_sent_log(LOG_FILE)

with open(CSV_FILE, newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        name  = row["name"]
        email = row["email"]

        if email in sent_log:
            print(f"⏭  Skipping {name} ({email}) — already sent")
            continue

        personal_line = personalized.get(
            email,
            "Your research areas closely align with our interests in software development and systems."
        )

        body = f"""Dear {name},

My name is Prajwal Khandare, and I am writing along with my colleague Sumedh Gaikwad. We are third-year B.E. students in Computer Engineering at Keystone School of Engineering, Savitribai Phule Pune University, Pune.

{personal_line} We are reaching out to sincerely express our interest in contributing to your research group as summer interns.

Over the past year, we have developed a strong interest in research and applied software development. Some of our notable projects include:

  • Hostelite : Hostel Management System: A web-based application using HTML, CSS, and JavaScript to manage student records, complaints, and administrative tasks.

  • Fitness & Meal Tracker: A web application for tracking workouts, daily meals, and calorie intake.

  • Cloud Storage Projects: Implementation of Network File Storage using Amazon EFS and Object Storage using Amazon S3.

We have developed technical skills in C, C++, Python, Java, HTML, CSS, JavaScript, and MySQL, along with strong fundamentals in Data Structures, Object-Oriented Programming, and Database Management Systems. We also have practical exposure to AWS services including EC2, S3, EFS, VPC, and IAM.

Additionally, we have co-authored a research paper presented at the INMEC2026 Conference.

We would sincerely appreciate the opportunity to assist with any ongoing or upcoming research in your group. Please find our resumes attached for your reference.

Also i am attaching the git-hub link for better understanding of the projects
Prajwal Khandare = https://github.com/harrypotter1808

Thank you very much for your time and consideration.

Sincerely,
Prajwal Khandare
Sumedh Gaikwad
B.E. Computer Engineering | Keystone School of Engineering, SPPU Pune"""

        try:
            message = create_message(SENDER_EMAIL, email, subject, body, attachments)
            success = send_with_backoff(service, message, name, email)
            if success:
                log_sent(LOG_FILE, email)
                print(f"✓  Sent to {name} ({email})")
        except Exception as e:
            print(f"✗  Failed for {name} ({email}): {e}")

        delay = random.uniform(60, 90)
        print(f"   Waiting {delay:.1f}s...")
        time.sleep(delay)

print("\n✅ Done! Check sent_log.txt for the full record.")