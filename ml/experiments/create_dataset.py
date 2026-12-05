from pathlib import Path
import pandas as pd

DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "datasets"
    / "information_dataset.csv"
)

examples = {
    "academic": [
        ("Assignment submission", "Submit the NLP assignment before Friday.", "email"),
        ("Semester examination", "Revise computer vision for the final exam.", "note"),
        ("Lecture schedule", "Machine learning lecture starts at 10 AM.", "calendar"),
        ("Research paper", "Complete the literature review for crop classification.", "document"),
        ("Lab practical", "Implement the perceptron algorithm in Python.", "note"),
        ("University notice", "Students must collect their examination admit cards.", "email"),
        ("Study plan", "Revise probability and linear algebra this week.", "note"),
        ("Project evaluation", "Prepare the academic project presentation.", "calendar"),
        ("Course registration", "Register for elective subjects next semester.", "email"),
        ("Viva preparation", "Study dependency parsing and feature structures.", "note"),
        ("Internal assessment", "The internal test covers three units.", "document"),
        ("Library books", "Return the database textbook before Monday.", "note"),
        ("Tutorial", "Solve the questions provided by the professor.", "document"),
        ("Academic results", "Semester examination grades have been published.", "email"),
        ("Thesis submission", "Submit the final dissertation to the department.", "email"),
        ("Class schedule", "Attend the operating systems lecture.", "calendar"),
        ("Homework", "Complete exercises on probability distributions.", "note"),
        ("Study material", "Chapter four explains neural network architectures.", "document"),
        ("Attendance", "Check the attendance requirement for laboratory classes.", "email"),
        ("Scholarship coursework", "Maintain the required academic credits this semester.", "document"),
    ],

    "career": [
        ("Placement drive", "Microsoft is hiring machine learning engineers.", "email"),
        ("Interview preparation", "Revise Python and SQL for the technical interview.", "note"),
        ("Job application", "Submit the resume before the application deadline.", "email"),
        ("Internship opening", "Applications are open for data science interns.", "email"),
        ("Recruitment assessment", "Complete the online coding assessment.", "calendar"),
        ("Resume update", "Add recent projects and technical certifications.", "note"),
        ("Offer letter", "Review the employment terms and joining date.", "document"),
        ("HR interview", "Prepare answers for the human resources round.", "calendar"),
        ("Job description", "The position requires experience with machine learning.", "document"),
        ("Professional networking", "Connect with recruiters on LinkedIn.", "note"),
        ("Career fair", "Explore employment opportunities at the campus fair.", "calendar"),
        ("Portfolio", "Publish the completed AI project on GitHub.", "note"),
        ("Recruiter message", "Your application has been shortlisted.", "email"),
        ("Salary negotiation", "Discuss compensation with the hiring manager.", "note"),
        ("Joining formalities", "Submit employment verification documents.", "email"),
        ("Technical round", "Prepare system design concepts for the interview.", "calendar"),
        ("Referral request", "Request an employee referral for the open position.", "note"),
        ("Hiring update", "The company has announced its selected candidates.", "email"),
        ("Professional profile", "Improve the resume summary and work experience.", "document"),
        ("Career planning", "Explore opportunities in artificial intelligence.", "note"),
    ],

    "meeting": [
        ("Team discussion", "Discuss project progress with the team at 3 PM.", "calendar"),
        ("Weekly sync", "Review completed tasks and upcoming milestones.", "calendar"),
        ("Client call", "Discuss customer requirements over a video call.", "email"),
        ("Meeting agenda", "Review the agenda before the scheduled discussion.", "document"),
        ("Standup", "Share progress and blockers with team members.", "calendar"),
        ("Conference call", "Join the scheduled online conference.", "email"),
        ("Meeting minutes", "Record decisions and discussion outcomes.", "document"),
        ("Planning session", "Discuss responsibilities and resource allocation.", "calendar"),
        ("Product review", "Present product updates to stakeholders.", "calendar"),
        ("Team invitation", "Please confirm your availability for the discussion.", "email"),
        ("Sprint planning", "Decide priorities for the upcoming sprint.", "calendar"),
        ("Feedback session", "Discuss performance and improvement suggestions.", "calendar"),
        ("Meeting rescheduled", "The discussion has moved to Thursday afternoon.", "email"),
        ("Brainstorming", "Exchange ideas with the project team.", "note"),
        ("Management discussion", "Review operational challenges with managers.", "calendar"),
        ("Workshop coordination", "Discuss arrangements with the organizing committee.", "calendar"),
        ("Review call", "Present the current status during the scheduled call.", "email"),
        ("Committee session", "Members will discuss proposed changes.", "calendar"),
        ("Discussion notes", "Summarize decisions from today's conversation.", "note"),
        ("Stakeholder alignment", "Arrange a discussion to agree on project objectives.", "note"),
    ],

    "finance": [
        ("Electricity bill", "Pay the electricity charges before the due date.", "email"),
        ("Bank statement", "Review monthly account transactions.", "document"),
        ("Rent payment", "Transfer the monthly rent to the landlord.", "note"),
        ("Credit card", "Clear the outstanding credit card balance.", "email"),
        ("Budget planning", "Allocate monthly income across expenses.", "note"),
        ("Tax documents", "Collect receipts for income tax filing.", "document"),
        ("Payment confirmation", "Your payment has been processed successfully.", "email"),
        ("Savings goal", "Set aside money for emergency expenses.", "note"),
        ("Insurance premium", "Renew the insurance policy before expiration.", "email"),
        ("Expense report", "Calculate total travel and food expenditure.", "document"),
        ("Loan installment", "The next EMI is due on Monday.", "email"),
        ("Invoice", "Review the amount payable for purchased services.", "document"),
        ("Bank deposit", "Deposit the received cheque into the account.", "note"),
        ("Subscription renewal", "The annual subscription fee will be deducted.", "email"),
        ("Refund status", "The refund has been credited to your bank account.", "email"),
        ("Investment statement", "Review the performance of the investment portfolio.", "document"),
        ("Transaction alert", "An amount was debited from your savings account.", "email"),
        ("Monthly expenses", "Track spending on transportation and utilities.", "note"),
        ("Fee receipt", "The payment receipt contains the transaction reference.", "document"),
        ("Financial planning", "Estimate expected income and expenditure.", "note"),
    ],

    "personal": [
        ("Grocery shopping", "Buy vegetables, milk and household supplies.", "note"),
        ("Birthday reminder", "Wish your friend a happy birthday tomorrow.", "calendar"),
        ("Travel plan", "Pack clothes and essentials for the weekend trip.", "note"),
        ("Family dinner", "Visit relatives for dinner on Sunday.", "calendar"),
        ("Exercise routine", "Go for a morning walk and complete stretching.", "note"),
        ("Doctor appointment", "Attend the scheduled health checkup.", "calendar"),
        ("Shopping list", "Purchase shoes and a new backpack.", "note"),
        ("Home cleaning", "Organize the bedroom and clean the kitchen.", "note"),
        ("Holiday plans", "Plan a vacation with family next month.", "note"),
        ("Reading list", "Finish reading the novel this weekend.", "note"),
        ("Friend invitation", "Join the birthday celebration on Saturday.", "email"),
        ("Laundry", "Wash clothes and arrange the wardrobe.", "note"),
        ("Meal preparation", "Prepare vegetables and plan meals for the week.", "note"),
        ("Hair appointment", "Visit the salon on Friday evening.", "calendar"),
        ("Personal goals", "Develop a consistent daily exercise habit.", "note"),
        ("Family visit", "Spend the afternoon with grandparents.", "calendar"),
        ("Home repair", "Arrange for the leaking tap to be repaired.", "note"),
        ("Weekend activity", "Watch a movie with friends.", "calendar"),
        ("Gift shopping", "Choose a present for the anniversary.", "note"),
        ("Daily routine", "Sleep early and prepare breakfast tomorrow.", "note"),
    ],

    "general": [
        ("Service announcement", "The website will undergo scheduled maintenance.", "email"),
        ("Newsletter", "Read the latest updates from the community.", "email"),
        ("Weather notice", "Heavy rainfall is expected in the region.", "email"),
        ("Public announcement", "The local authority has issued new guidelines.", "document"),
        ("Software update", "A new version of the application is available.", "email"),
        ("General information", "The facility remains closed on public holidays.", "document"),
        ("System notification", "The server has restarted successfully.", "email"),
        ("Policy update", "Updated terms of service are now available.", "document"),
        ("Transport notice", "Bus routes have been temporarily changed.", "email"),
        ("Community bulletin", "Information about local events has been published.", "document"),
        ("Website notice", "Some online services may be temporarily unavailable.", "email"),
        ("Technology news", "A new computing technology has been announced.", "document"),
        ("Delivery notification", "The parcel has reached the distribution center.", "email"),
        ("Operating hours", "The facility will open at nine in the morning.", "document"),
        ("Security announcement", "The platform has released a security update.", "email"),
        ("Public holiday", "Government offices will remain closed tomorrow.", "email"),
        ("Network update", "Internet services have been restored.", "email"),
        ("Product announcement", "The latest software features are now available.", "document"),
        ("Community update", "New public facilities have been inaugurated.", "document"),
        ("Information bulletin", "Updated contact information is available online.", "email"),
    ],
}

records = []

for category, samples in examples.items():
    for title, content, source in samples:
        records.append({
            "title": title,
            "content": content,
            "source": source,
            "category": category
        })

df = pd.DataFrame(records)

# Shuffle the dataset reproducibly
df = df.sample(frac=1, random_state=42)
df = df.reset_index(drop=True)

DATASET_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(DATASET_PATH, index=False)

print("Dataset created successfully!")
print("Location:", DATASET_PATH)
print("Dataset shape:", df.shape)

print("\nCategory distribution:")
print(df["category"].value_counts())

print("\nFirst five records:")
print(df.head().to_string(index=False))