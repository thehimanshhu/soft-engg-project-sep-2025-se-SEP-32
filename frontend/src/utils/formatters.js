export const formatSalary = (salary) => {
   if (!salary) return '-';
   const parts = salary.split('-').map(s => s.trim());
   
   return parts
     .map((part) => {
       // If already formatted with ₹ and L, return as-is
       if (part.includes('₹') && part.includes('L')) {
         return part;
       }
       
       // Extract numeric value
       const n = parseInt(part.replace(/[^\d]/g, ''), 10);
       if (isNaN(n)) return part;
       
       // Format based on value
       if (n >= 100000) {
         return '₹' + (n / 100000).toFixed(n % 100000 === 0 ? 0 : 1) + 'L';
       }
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
