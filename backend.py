from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini API
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")
genai.configure(api_key=api_key)

app = FastAPI(title="AI Financial Advisor API")

# Define Data Model for User Input
class UserProfile(BaseModel):
    profile_type: str # e.g., Student, Professional, Retiree
    income: float
    expenses: float
    savings: float
    debts: float
    goals: str

@app.post("/analyze")
async def analyze_finances(data: UserProfile):
    try:
        # 1. Financial Analysis Logic
        savings_rate = ((data.income - data.expenses) / data.income) * 100 if data.income > 0 else 0
        dti_ratio = (data.debts / data.income) * 100 if data.income > 0 else 0
        net_cash_flow = data.income - data.expenses

        metrics = {
            "savings_rate": round(savings_rate, 2),
            "dti_ratio": round(dti_ratio, 2),
            "net_cash_flow": net_cash_flow
        }

        # 2. Generate Personalized AI Prompt
        prompt = f"""
        You are an expert AI Financial Advisor. Provide a structured, data-driven financial plan for a {data.profile_type}.
        
        User Data:
        - Monthly Income: ₹{data.income}
        - Monthly Expenses: ₹{data.expenses}
        - Current Savings: ₹{data.savings}
        - Outstanding Debt: ₹{data.debts}
        - Financial Goals: {data.goals}
        
        Calculated Metrics:
        - Savings Rate: {metrics['savings_rate']}%
        - Debt-to-Income Ratio: {metrics['dti_ratio']}%
        - Net Monthly Cash Flow: ₹{metrics['net_cash_flow']}
        
        Please provide:
        1. A brief assessment of their current financial health.
        2. Actionable advice on budgeting and debt reduction.
        3. Specific investment/savings strategies to achieve their stated goals.
        Keep the tone professional, encouraging, and easy to understand.
        """

        # 3. Call Gemini 2.0 Flash Model (Using 'gemini-2.0-flash' or fallback to 'gemini-1.5-flash' depending on your API access)
        model = genai.GenerativeModel('gemini-2.5-flash') # Substitute with 'gemini-2.0-flash' when fully available in your region
        response = model.generate_content(prompt)

        return {
            "metrics": metrics,
            "advice": response.text
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
