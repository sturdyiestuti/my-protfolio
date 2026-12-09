const contactValues = {
  email: 'stutikhatiwada.19@gmail.com',
  whatsapp: '9808720620',
  phonePrimary: '9841378737',
  instagram: 'https://www.instagram.com/stutiikhatiwada/',
  linkedin: 'https://www.linkedin.com/in/stuti-khatiwada-5ba019347/',
  github: 'https://github.com/sturdyiestuti',
};

const profileLink = (value) => value || null;
const phoneLink = (value) => (value ? `tel:+977${value.replace(/\D/g, '')}` : null);
const whatsappLink = (value) => {
  const number = value.replace(/\D/g, '');
  return number ? `https://wa.me/977${number}` : null;
};

export const contactInfo = [
  {
    id: 'email',
    label: 'Email',
    value: contactValues.email || '[Email address to be added]',
    href: contactValues.email ? `mailto:${contactValues.email}` : null,
    placeholder: '[Email address to be added]',
  },
  {
    id: 'whatsapp',
    label: 'WhatsApp',
    value: contactValues.whatsapp || '[WhatsApp number to be added]',
    href: whatsappLink(contactValues.whatsapp),
    placeholder: '[WhatsApp number to be added]',
  },
  {
    id: 'phonePrimary',
    label: 'Primary phone number',
    value: contactValues.phonePrimary || '[Primary phone number to be added]',
    href: phoneLink(contactValues.phonePrimary),
    placeholder: '[Primary phone number to be added]',
  },
  {
    id: 'instagram',
    label: 'Instagram',
    value: contactValues.instagram || '[Instagram profile to be added]',
    href: profileLink(contactValues.instagram),
    placeholder: '[Instagram profile to be added]',
  },
  {
    id: 'linkedin',
    label: 'LinkedIn',
    value: contactValues.linkedin || '[LinkedIn profile to be added]',
    href: profileLink(contactValues.linkedin),
    placeholder: '[LinkedIn profile to be added]',
  },
  {
    id: 'github',
    label: 'GitHub',
    value: contactValues.github || '[GitHub profile to be added]',
    href: profileLink(contactValues.github),
    placeholder: '[GitHub profile to be added]',
  },
];
