const categoryLabels = {
  mcq: "Multiple Choice Questions",
  fill_blank: "Fill in the Blanks",
  short: "Short Answer Questions",
  long: "Long Answer Questions"
};

// Example questions
let questions = [
  { category: "mcq", text: "What is 2 + 3? A)1 B)2 C)3 D)5" },
  { category: "mcq", text: "Which of the following is prime? A)4 B)5 C)6 D)8" },
  { category: "short", text: "Solve: x² - 5x + 6 = 0" },
  { category: "long", text: "Explain Newton's Laws of Motion with examples." }
];

let selected = {};

function renderQuestions() {
  const grouped = {};
  questions.forEach(q => {
    if (!grouped[q.category]) grouped[q.category] = [];
    grouped[q.category].push(q);
  });

  const container = document.getElementById("questionsList");
  container.innerHTML = '';

  const order = ['mcq', 'fill_blank', 'short', 'long'];
  order.forEach(cat => {
    if (!grouped[cat]) return;
    const title = document.createElement('h6');
    title.textContent = categoryLabels[cat];
    container.appendChild(title);

    grouped[cat].forEach(q => {
      const div = document.createElement('div');
      div.className = 'border rounded p-2 mb-2';
      div.innerHTML = `<p class="mb-1">${q.text}</p>`;
      const btn = document.createElement('button');
      btn.className = 'btn btn-sm btn-outline-primary';
      btn.textContent = 'Add';
      btn.onclick = () => addToPaper(q);
      div.appendChild(btn);
      container.appendChild(div);
    });
  });
}

function addToPaper(q) {
  if (!selected[q.category]) selected[q.category] = [];
  selected[q.category].push(q);
  renderPaper();
}

function removeFromPaper(cat, index) {
  selected[cat].splice(index, 1);
  renderPaper();
}

function renderPaper() {
  const container = document.getElementById('generatedPaper');
  container.innerHTML = '';
  let total = 0;

  Object.keys(selected).forEach(cat => {
    const section = document.createElement('div');
    const marksInput = document.createElement('input');
    marksInput.type = 'number';
    marksInput.value = 1;
    marksInput.min = 1;
    marksInput.className = 'form-control form-control-sm mb-2 marksinput';
    marksInput.dataset.cat = cat;
    marksInput.onchange = renderPaper;

    const questionsDiv = document.createElement('div');
    questionsDiv.className = 'mb-3';

    selected[cat].forEach((q, i) => {
      const qDiv = document.createElement('div');
      qDiv.className = 'border rounded p-2 mb-1';
      qDiv.innerHTML = `<p class="mb-1">${q.text}</p>`;
      const btn = document.createElement('button');
      btn.className = 'btn btn-sm btn-outline-danger';
      btn.textContent = 'Remove';
      btn.onclick = () => removeFromPaper(cat, i);
      qDiv.appendChild(btn);
      questionsDiv.appendChild(qDiv);
    });

    const count = selected[cat].length;
    const marks = Number(marksInput.value);
    total += count * marks;

    section.innerHTML = `<b>${categoryLabels[cat]}</b> — Selected: ${count} | Marks per question: `;
    section.appendChild(marksInput);
    section.appendChild(questionsDiv);
    container.appendChild(section);
  });

  const totalDiv = document.createElement('div');
  totalDiv.innerHTML = `<b>Total Marks: ${total}</b>`;
  container.appendChild(totalDiv);
}

function buildPayload() {
  const payload = {
    school: document.getElementById('schoolName').value,
    exam: document.getElementById('examName').value,
    time: document.getElementById('totalTime').value,
    declared_total_marks: document.getElementById('declaredTotalMarks').value,
    categories: []
  };

  Object.keys(selected).forEach(cat => {
    const marks = Number(document.querySelector(`.marksinput[data-cat="${cat}"]`).value || 1);
    payload.categories.push({
      category: cat,
      marks_per_question: marks,
      questions: selected[cat]
    });
  });

  return payload;
}

async function downloadPdf() {
  const payload = buildPayload();
  const res = await fetch('/download/pdf', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'question_paper.pdf';
  a.click();
}

async function downloadDocx() {
  const payload = buildPayload();
  const res = await fetch('/download/docx', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'question_paper.docx';
  a.click();
}

window.onload = renderQuestions;
