export const formatSalary = (salary) => {
  if (!salary) return '-';
  return salary
    .split('-')
    .map((s) => {
      const n = parseInt(s.replace(/[^\d]/g, ''), 10);
      if (isNaN(n)) return s.trim();
      if (n >= 100000)
        return '₹' + (n / 100000).toFixed(n % 100000 === 0 ? 0 : 1) + 'L';
      return '₹' + n;
    })
    .join(' - ');
};

export const formatDate = (dateString) => {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
};
