export const en = {
  nav: {
    brandSubtitle: "Applicant Portal",
    home: "Home",
    checkScore: "Check Score",
    uploadBills: "Upload Bills",
    faqs: "FAQs",
    help: "Help",
    lenderLink: "Lender Console",
    langSwitch: "English | हिंदी"
  },
  landing: {
    badge: "Empowering Financial Inclusion",
    title: "Understand Your Alternative Credit Assessment",
    subtitle: "Check your CreditBridge Score, understand key financial habits, and receive personalized guidance—all without traditional credit bureau reports.",
    formLabel: "Enter your Applicant ID",
    inputPlaceholder: "e.g. APP_00001",
    submitBtn: "Check Credit Score",
    sampleTitle: "Try Sample Profiles",
    sampleDesc: "Click a profile below to explore how CreditBridge evaluates alternative financial signals:",
    sampleLow: "Low Risk Profile",
    sampleMed: "Medium Risk Profile",
    sampleUnderbanked: "Underbanked Micro-Entrepreneur",
    faqTitle: "Frequently Asked Questions",
    faqSubtitle: "Everything you need to know about your alternative credit evaluation"
  },
  uploadGuidance: {
    badge: "Document Guidance Placeholder",
    title: "Uploading Utility & Telecom Bills",
    subtitle: "Learn how uploading digital payment receipts and bills helps strengthen your alternative credit score.",
    supportedDocsTitle: "Supported Document Types",
    doc1Title: "Utility Bills",
    doc1Desc: "Electricity, water, gas, or municipal utility payment receipts showing consistent on-time payment history.",
    doc2Title: "Mobile & Telecom Recharges",
    doc2Desc: "Monthly airtime recharge statements demonstrating regular communication expenditure.",
    doc3Title: "Digital Wallet Transactions",
    doc3Desc: "Mobile wallet transfer summaries or QR payment history indicating business cash flow.",
    guidelinesTitle: "Preparation Guidelines",
    g1: "Ensure full account holder name and date are clearly readable.",
    g2: "PDF or clear image scans (PNG, JPG) up to 5MB are accepted.",
    g3: "Do not upload sensitive personal identification passcodes or CVV numbers.",
    disclaimer: "Document processing feature is an upcoming module. Uploaded files will be processed strictly in memory.",
    uploadSuccess: "Upload successful",
    invalidPdf: "Invalid PDF",
    fileTooLarge: "File is too large",
    unableToRead: "Unable to read this document",
    maxLimitReached: "Maximum documents limit reached (max 5 files)",
    dragDropText: "Drag and drop your PDF bills here, or click to browse",
    supportedTypesNotice: "Supported format: PDF only (.pdf). Max 10MB per file."
  },
  processingSteps: {
    step1: "Documents uploaded",
    step2: "Reading documents",
    step3: "Extracting information",
    step4: "Creating financial profile",
    step5: "Calculating CreditBridge Score"
  },
  resultPage: {
    title: "Your CreditBridge Score Result",
    subtitle: "Calculated from your uploaded utility & financial documents",
    yourScore: "Your CreditBridge Score",
    scaleNotice: "Alternative Scale: 300 – 900",
    repaymentProb: "Estimated Repayment Probability",
    docsAnalyzed: "Documents Analyzed",
    summaryTitle: "Financial Behavior Summary",
    summaryText: "Based on the uploaded bills, your financial profile exhibits consistent payment punctuality and regular monthly recurring activity.",
    helpingTitle: "What's helping your score?",
    improvingTitle: "What could improve your score?",
    backToUpload: "Upload More Documents",
    disclaimerText: "CreditBridge Score is an academic prototype generated from uploaded financial documents. It is not a CIBIL/FICO score and does not guarantee loan approval."
  },
  helpPage: {
    title: "Applicant Help & Support",
    subtitle: "Need assistance understanding your score or searching for your applicant ID?",
    card1Title: "How to Find Your Applicant ID?",
    card1Desc: "Your Applicant ID (e.g. APP_00001) is provided by your partner micro-finance institution or participating lender upon registration.",
    card2Title: "Understanding Score Factors",
    card2Desc: "Scores are computed based on payment punctuality, recharge consistency, transaction volume, and business tenure.",
    card3Title: "Academic Research Support",
    card3Desc: "For research inquiries regarding CreditBridge synthetic benchmarking, contact support@creditbridge.org."
  },
  lenderGuard: {
    title: "Lender Console Passkey Required",
    subtitle: "Direct access to internal ML dashboards, XGBoost benchmarks, and model governance requires lender authorization.",
    passkeyLabel: "Enter Lender Passkey",
    passkeyPlaceholder: "Enter passkey (default: lender123)",
    submitBtn: "Unlock Console",
    cancelBtn: "Return to Applicant Portal",
    invalidPasskey: "Invalid passkey. Use 'lender123' for demonstration access."
  },
  faqs: [
    {
      q: "1. What is CreditBridge?",
      a: "CreditBridge is an AI-driven alternative credit assessment platform designed for unbanked and underbanked individuals. It evaluates non-traditional financial signals like utility payments, mobile airtime recharges, and digital wallet transactions to estimate creditworthiness."
    },
    {
      q: "2. How does CreditBridge calculate my score?",
      a: "CreditBridge uses a champion machine learning model that analyzes payment punctuality ratio, airtime recharge consistency, digital transaction turnover, micro-business tenure, and income growth to output a 300 to 900 score."
    },
    {
      q: "3. What documents can I upload?",
      a: "You can upload PDF or image receipts of electricity bills, water bills, gas bills, mobile airtime recharge histories, and digital wallet transaction statements."
    },
    {
      q: "4. Why do you need my bills?",
      a: "Utility and telecom bills provide empirical evidence of your recurring payment punctuality and financial consistency, which helps build a credit score without needing traditional bank credit history."
    },
    {
      q: "5. Is this a real CIBIL/FICO score?",
      a: "No. CreditBridge is an academic research prototype. Its score is not a CIBIL or FICO bureau rating and does not represent an official credit bureau file."
    },
    {
      q: "6. Does this guarantee a loan?",
      a: "No. CreditBridge does not guarantee loan approval under any circumstances. Final lending decisions rest entirely with participating financial institutions."
    },
    {
      q: "7. How can I improve my score?",
      a: "You can improve your score by paying utility bills on time, maintaining regular monthly mobile recharges, keeping consistent digital wallet turnover, and maintaining steady business inventory purchases."
    },
    {
      q: "8. What happens to my uploaded documents?",
      a: "Uploaded documents are processed securely in memory to extract metadata and are not sold or shared with unauthorized third parties."
    },
    {
      q: "9. Why couldn't my document be processed?",
      a: "A document may fail processing if the file is blurry, password-protected, corrupt, unreadable, or in an unsupported file format."
    },
    {
      q: "10. Can I upload multiple bills?",
      a: "Yes. Uploading multiple consecutive monthly bills helps establish a longer payment streak, which positively impacts your score."
    },
    {
      q: "11. Is my information safe?",
      a: "Yes. All data processing adheres to strict data privacy guidelines. Protected demographic attributes are excluded from model training to ensure structural fairness."
    },
    {
      q: "12. Can I download my report?",
      a: "Yes. You can view your assessment summary online and save your score breakdown for personal reference."
    },
    {
      q: "13. What happens if I upload the wrong document?",
      a: "If an invalid or unrelated document is uploaded, the system will flag the document as unverified and invite you to re-upload the correct bill."
    },
    {
      q: "14. Why can my score change after uploading additional bills?",
      a: "Uploading new bill receipts updates your payment streak and consistency ratios. Consistent on-time bills increase your score, while missed or irregular bills may adjust it downward."
    }
  ],
  scorePage: {
    backToLookup: "Back to Applicant Lookup",
    idLabel: "Applicant ID",
    yourScore: "Your CreditBridge Score",
    scaleNotice: "Alternative Scale: 300 – 900",
    repaymentProb: "Estimated Repayment Probability",
    repaymentDesc: "Calculated from your mobile airtime, utility bill punctuality, and digital wallet history.",
    riskTier: "Risk Category",
    riskLow: "Low Risk",
    riskMedium: "Medium Risk",
    riskHigh: "High Risk",
    recommendation: "Evaluation Status",
    helpingTitle: "What's helping your score?",
    helpingDesc: "These positive financial habits strengthen your alternative credit score:",
    improvingTitle: "What could improve your score?",
    improvingDesc: "Actionable steps to build a stronger credit profile over time:",
    loadingText: "Loading your credit assessment...",
    errorTitle: "Applicant Profile Not Found",
    errorDesc: "We could not find a credit assessment record for ID:"
  },
  positiveHabits: {
    repayment: "Consistent past credit repayment history",
    recharge: "Regular monthly mobile airtime top-ups",
    utility: "On-time utility bill payment streak",
    wallet: "Stable digital wallet transaction turnover",
    business: "Established micro-business operation tenure"
  },
  improvementTips: {
    inventory: "Increase regular business inventory purchases",
    wallet: "Maintain steady monthly digital wallet transfers",
    recharge: "Top up mobile airtime consistently each month",
    income: "Maintain steady monthly earnings to reduce volatility",
    utility: "Keep utility payments prompt and consecutive"
  },
  disclaimer: {
    title: "Academic Prototype & Non-Bureau Disclaimer",
    mainText: "CreditBridge is an academic prototype. Its score is not a CIBIL/FICO score and is not a guarantee of loan approval.",
    noticeText: "This evaluation is for educational and research insights only. You are not guaranteed a loan, and this score does not represent an official CIBIL, FICO, or credit bureau rating."
  }
};
