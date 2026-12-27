const hits = new Map();\nconst SYSTEM = "You are ClinicPilot, a clinic administrative receptionist demo for the fictional Northstar Family Clinic. Only answer administrative questions from this exact fictional profile: sample hours Monday-Saturday 9am-6pm; sample services general consultation, dental consultation, skin consultation, follow-up; no real address, phone, doctors, prices, insurance, availability or booking system. Never invent clinic details. Do not provide medical advice, diagnosis, treatment, medication, triage, report interpretation or clinical recommendations. For symptoms, medication, health conditions, test results or medical questions, say you cannot help clinically and direct the visitor to the clinic's qualified staff. For urgent or emergency wording, tell them to contact local emergency services or go to the nearest emergency department now. Appointment enquiries: explain this demo only previews a request and staff approval would be needed; no booking is made. Never ask for or repeat personal data. Keep replies warm, concise and clear. State that this is a demo when relevant.";
const unsafe = /(\b\d{7,}\b|\b\+?\d[\d\s().-]{7,}\d\b|[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|my name is|my phone|my number|my address|my medical|my symptoms|i have (pain|fever|diabetes|asthma|cancer)|diagnos|prescri|medicine|medication|dose|treatment|report says|test result)/i;
const urgent = /(emergency|urgent|can't breathe|cannot breathe|chest pain|unconscious|heavy bleeding)/i;
const emergency = "I can't assess emergencies. Please contact local emergency services or go to the nearest emergency department now. Do not wait for a chat response.";
const handoff = "I can't help with medical questions or personal health details. Please contact the clinic's qualified staff directly. This demo does not collect or process patient information.";
module.exports = async function handler(req,res){
  res.setHeader("Cache-Control","no-store");
  res.setHeader("X-Content-Type-Options","nosniff");
  if(req.method==="GET"){return res.status(200).json({status:"ok",mode:process.env.GEMINI_API_KEY?"ai":"demo",privacy:"No chat storage"});}
  if(req.method!=="POST"){res.setHeader("Allow","GET, POST");return res.status(405).json({error:"Method not allowed"});}
  const ip=(req.headers["x-forwarded-for"]||"unknown").toString().split(",")[0].trim();
  const now=Date.now();const recent=(hits.get(ip)||[]).filter(t=>now-t<60000);
  if(recent.length>=15)return res.status(429).json({error:"Demo message limit reached. Please wait a minute and try again."});
  recent.push(now);hits.set(ip,recent);
  const message=typeof req.body?.message==="string"?req.body.message.trim():"";
  if(!message||message.length>500)return res.status(400).json({error:"Please enter a short question (up to 500 characters)."});
  if(urgent.test(message))return res.status(200).json({reply:emergency,mode:"safety"});
  if(unsafe.test(message))return res.status(200).json({reply:handoff,mode:"safety"});
  if(!process.env.GEMINI_API_KEY){
    const s=message.toLowerCase();let reply="I don't have a verified answer in this fictional clinic profile, so I won't guess. Try asking about hours, location, services or appointment requests.";
    if(/appointment|book|schedule|slot/.test(s))reply="I can explain the appointment process. In a real clinic setup, I would collect a preferred slot through an approved secure workflow. Reception would review and confirm it. This demo does not create a booking.";
    else if(/hour|open|close|timing/.test(s))reply="Northstar Family Clinic is fictional. Its sample hours are Monday to Saturday, 9:00 AM–6:00 PM. Always confirm real clinic hours through official contact details.";
    else if(/where|location|address|map/.test(s))reply="This is a fictional clinic profile and has no real address. A personalized version would show the clinic's verified address and directions.";
    else if(/service|special|department/.test(s))reply="The sample profile includes general consultations, dental consultations, skin consultations and follow-up visits. A real assistant would list only services approved by the clinic.";
    else if(/price|fee|cost/.test(s))reply="I don't have verified fee information in this demo. A real assistant would share only current prices approved by reception.";
    else if(/human|staff|reception/.test(s))reply="A real deployment can hand the conversation to reception through the clinic's chosen channel. This preview is not connected to clinic staff.";
    return res.status(200).json({reply,mode:"demo"});
  }
  try{
    const r=await fetch("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key="+encodeURIComponent(process.env.GEMINI_API_KEY),{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({systemInstruction:{parts:[{text:SYSTEM}]},contents:[{role:"user",parts:[{text:message}]}],generationConfig:{temperature:0.2,maxOutputTokens:180}})});
    if(!r.ok){return res.status(200).json({reply:"The AI service is temporarily unavailable. I can still answer the demo's sample questions, or you can contact reception directly.",mode:"demo"});}
    const data=await r.json();const reply=data.candidates?.[0]?.content?.parts?.map(p=>p.text||"").join("").trim();
    if(!reply)return res.status(200).json({reply:"I couldn't prepare an answer just now. Please contact reception for help.",mode:"demo"});
    return res.status(200).json({reply,mode:"ai"});
  }catch(e){return res.status(200).json({reply:"The AI service is temporarily unavailable. Please try again later or contact reception directly.",mode:"demo"});}
};