(() => {
  const year = document.getElementById("year");
  if (year) year.textContent = String(new Date().getFullYear());

  const menuButton = document.querySelector(".menu-toggle");
  const nav = document.querySelector(".desktop-nav");
  if (menuButton && nav) {
    menuButton.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      menuButton.setAttribute("aria-expanded", String(open));
      menuButton.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
    });
    nav.querySelectorAll("a").forEach(link => link.addEventListener("click", () => {
      nav.classList.remove("open");
      menuButton.setAttribute("aria-expanded", "false");
    }));
  }

  document.querySelectorAll(".faq-question").forEach(button => {
    button.addEventListener("click", () => {
      const item = button.closest(".faq-item");
      const open = item.classList.toggle("open");
      button.setAttribute("aria-expanded", String(open));
    });
  });

  const revealItems = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    revealItems.forEach(item => observer.observe(item));
  } else {
    revealItems.forEach(item => item.classList.add("visible"));
  }

  const sampleExamples = {
    product: {
      question: "Do you sell laptops?",
      answer: "Laptops are not listed in the sample store catalogue I can access, so I can’t confirm that the store sells them. I can pass your question to the team for confirmation.",
      rule: "Rule: don't invent products; offer staff confirmation."
    },
    stock: {
      question: "Is this item in stock right now?",
      answer: "I can share product details that the store has approved, but I don't have a verified live stock connection in this example. The store team can confirm current availability.",
      rule: "Rule: never claim live stock without a verified inventory connection."
    },
    order: {
      question: "Where is my order?",
      answer: "I can’t access private order records in this example. Please contact the store’s support team with your order reference so they can check it securely.",
      rule: "Rule: private order lookups require an approved integration and secure handoff."
    }
  };
  const sampleQuestion = document.getElementById("sample-question");
  const sampleAnswer = document.getElementById("sample-answer");
  const sampleRule = document.getElementById("sample-rule");
  document.querySelectorAll(".sample-prompt").forEach(button => {
    button.addEventListener("click", () => {
      const example = sampleExamples[button.dataset.example];
      if (!example || !sampleQuestion || !sampleAnswer || !sampleRule) return;
      document.querySelectorAll(".sample-prompt").forEach(item => item.classList.toggle("active", item === button));
      sampleQuestion.textContent = example.question;
      sampleAnswer.textContent = example.answer;
      sampleRule.textContent = example.rule;
    });
  });
})();
