(function () {
  function formatCurrency(num, currency = 'INR', locale = 'en-IN') {
    try {
      return new Intl.NumberFormat(locale, { style: 'currency', currency }).format(num);
    } catch (e) {
      // Fallback simple formatting
      return '₹' + (Math.round(num * 100) / 100).toLocaleString();
    }
  }

  function calcEMI(P, annualRatePct, tenureMonths, type = 'compound') {
    const n = tenureMonths;
    const rMonthly = (annualRatePct / 12) / 100; // monthly rate

    if (type === 'simple') {
      // Simple Interest EMI using standard formula
      if (rMonthly === 0) {
        const emi = P / n;
        return { emi, totalPayment: P, totalInterest: 0 };
      }
      const pow = Math.pow(1 + rMonthly, n);
      const emi = P * rMonthly * pow / (pow - 1);
      const totalPayment = emi * n;
      const totalInterest = totalPayment - P;
      return { emi, totalPayment, totalInterest };
    }

    // Reducing balance (compound) EMI - to be updated
    if (rMonthly === 0) {
      const emi = P / n;
      return { emi, totalPayment: P, totalInterest: 0 };
    }
    const pow = Math.pow(1 + rMonthly, n);
    const emi = P * rMonthly * pow / (pow - 1);
    const totalPayment = emi * n;
    const totalInterest = totalPayment - P;
    return { emi, totalPayment, totalInterest };
  }

  function buildAmortization(P, annualRatePct, tenureMonths, emi, type = 'compound') {
    const r = (annualRatePct / 12) / 100;
    let balance = P;
    const rows = [];

    if (type === 'simple') {
      // Simple Interest on Diminishing Balance
      // Interest calculated on remaining balance each month (simple, not compounded)
      const r = (annualRatePct / 100) / 12; // monthly rate for simple interest
      for (let m = 1; m <= tenureMonths; m++) {
        const opening = balance;
        const interest = opening * r; // simple interest on remaining balance
        const principal = emi - interest;
        balance = Math.max(0, opening - principal);
        rows.push({
          month: m,
          opening,
          interest,
          principal,
          emi,
          closing: balance,
        });
      }
      return rows;
    }

    // Reducing balance schedule
    for (let m = 1; m <= tenureMonths; m++) {
      const interest = balance * r;
      let principal = emi - interest;
      if (m === tenureMonths) {
        principal = balance;
      }
      const opening = balance;
      balance = Math.max(0, balance - principal);
      rows.push({
        month: m,
        opening,
        interest,
        principal,
        emi: m === tenureMonths ? (principal + interest) : emi,
        closing: balance
      });
    }
    return rows;
  }

  function parsePositiveFloat(value) {
    const n = parseFloat(value);
    return Number.isFinite(n) && n > 0 ? n : null;
  }

  function parsePositiveInt(value) {
    const n = parseInt(value, 10);
    return Number.isInteger(n) && n > 0 ? n : null;
  }

  function showMessage(el, text, type) {
    el.textContent = text;
    el.classList.remove('success', 'error');
    if (type) el.classList.add(type);
    el.style.display = text ? 'block' : 'none';
  }

  document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('emiForm');
    if (!form) return;

    const amountEl = document.getElementById('amount');
    const rateEl = document.getElementById('rate');
    const tenureEl = document.getElementById('tenure');
    const tenureUnitEl = document.getElementById('tenureUnit');
    const msgEl = document.getElementById('emi-messages');
    const interestTypeEl = document.getElementById('interestType');

    const amountRange = document.getElementById('amountRange');
    const rateRange = document.getElementById('rateRange');
    const tenureRange = document.getElementById('tenureRange');
    const amountValue = document.getElementById('amountValue');
    const rateValue = document.getElementById('rateValue');
    const tenureValue = document.getElementById('tenureValue');

    const emiResults = document.getElementById('emiResults');
    const emiValueEl = document.getElementById('emiValue');
    const totalInterestEl = document.getElementById('totalInterest');
    const totalPaymentEl = document.getElementById('totalPayment');
    const amortTableBody = document.querySelector('#amortTable tbody');

    // Prefill from query params if provided
    try {
      const params = new URLSearchParams(location.search);
      if (params.has('amount')) amountEl.value = params.get('amount');
      if (params.has('rate')) rateEl.value = params.get('rate');
      if (params.has('tenure')) tenureEl.value = params.get('tenure');
      if (params.has('unit')) tenureUnitEl.value = params.get('unit');
    } catch (e) {}

    function syncRangesFromInputs() {
      // Clamp and sync range sliders
      function clamp(val, min, max) { return Math.min(Math.max(val, min), max); }
      amountRange.value = clamp(parsePositiveFloat(amountEl.value) ?? 10000, +amountRange.min, +amountRange.max);
      rateRange.value = clamp(parsePositiveFloat(rateEl.value) ?? 10, +rateRange.min, +rateRange.max);
      // Tenure depends on unit
      const unit = tenureUnitEl.value === 'months' ? 'months' : 'years';
      if (unit === 'years') {
        tenureRange.min = 1; tenureRange.max = 30; tenureRange.step = 1;
        tenureRange.value = clamp(parsePositiveInt(tenureEl.value) ?? 5, 1, 30);
      } else {
        tenureRange.min = 1; tenureRange.max = 360; tenureRange.step = 1;
        tenureRange.value = clamp(parsePositiveInt(tenureEl.value) ?? 60, 1, 360);
      }
    }

    function updateDisplayedValues() {
      amountValue.textContent = formatCurrency(parsePositiveFloat(amountRange.value) || 0);
      rateValue.textContent = (parseFloat(rateRange.value) || 0).toFixed(2) + ' %';
      const unit = tenureUnitEl.value === 'months' ? 'months' : 'years';
      tenureValue.textContent = tenureRange.value + ' ' + (unit === 'years' ? 'years' : 'months');
    }

    function recalc() {
      showMessage(msgEl, '', null);
      const P = parsePositiveFloat(amountEl.value);
      const R = parsePositiveFloat(rateEl.value);
      const T = parsePositiveInt(tenureEl.value);
      const unit = tenureUnitEl.value === 'months' ? 'months' : 'years';
      const type = (interestTypeEl.value === 'simple') ? 'simple' : 'compound';

      if (P === null || R === null || T === null) return;
      const n = unit === 'years' ? T * 12 : T;
      if (n > 1200) return showMessage(msgEl, 'Tenure is too large. Please enter a smaller value.', 'error');

      const { emi, totalPayment, totalInterest } = calcEMI(P, R, n, type);
      emiValueEl.textContent = formatCurrency(emi);
      totalInterestEl.textContent = formatCurrency(totalInterest);
      totalPaymentEl.textContent = formatCurrency(totalPayment);
      emiResults.style.display = 'block';

      const rows = buildAmortization(P, R, n, emi, type);
      amortTableBody.innerHTML = '';
      const frag = document.createDocumentFragment();
      rows.forEach((row) => {
        const tr = document.createElement('tr');
        function td(text, alignRight) {
          const cell = document.createElement('td');
          cell.textContent = text;
          cell.style.padding = '6px 8px';
          cell.style.borderBottom = '1px solid #f1f5f9';
          if (alignRight) cell.style.textAlign = 'right';
          tr.appendChild(cell);
        }
        td(String(row.month));
        td(formatCurrency(row.opening), true);
        td(formatCurrency(row.interest), true);
        td(formatCurrency(row.principal), true);
        td(formatCurrency(row.emi), true);
        td(formatCurrency(row.closing), true);
        frag.appendChild(tr);
      });
      amortTableBody.appendChild(frag);
    }

    // Initialize defaults if empty
    if (!amountEl.value) amountEl.value = 500000;
    if (!rateEl.value) rateEl.value = 10.5;
    if (!tenureEl.value) tenureEl.value = 5; // years by default

    syncRangesFromInputs();
    updateDisplayedValues();

    // Bind range <-> input syncing
    amountRange.addEventListener('input', function(){ amountEl.value = amountRange.value; updateDisplayedValues(); recalc(); });
    rateRange.addEventListener('input', function(){ rateEl.value = rateRange.value; updateDisplayedValues(); recalc(); });
    tenureRange.addEventListener('input', function(){ tenureEl.value = tenureRange.value; updateDisplayedValues(); recalc(); });

    amountEl.addEventListener('change', function(){ syncRangesFromInputs(); updateDisplayedValues(); recalc(); });
    rateEl.addEventListener('change', function(){ syncRangesFromInputs(); updateDisplayedValues(); recalc(); });
    tenureEl.addEventListener('change', function(){ syncRangesFromInputs(); updateDisplayedValues(); recalc(); });

    tenureUnitEl.addEventListener('change', function(){ syncRangesFromInputs(); updateDisplayedValues(); recalc(); });
    interestTypeEl.addEventListener('change', function(){ recalc(); });

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      recalc();
    });
  });
})();
