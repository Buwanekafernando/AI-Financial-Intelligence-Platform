// Precomputed examples. Only chart geometry is approximate.
export const businesses=['Ceytrix','Example Trading Company','Example Retail Business']
export const periods=['FY 2025','FY 2024']
export const roles=['Owner','Administrator','Analyst','Viewer','Unresolved']
export const scenarios=['Approved','Partial approval','Missing financial data','Draft','Awaiting review',
  'Reconciliation issue','No comparison','Empty workspace','Loading','Refreshing','Error','Permission denied']
export const statements=['Income statement','Balance sheet','Cash flow statement']
export const memberships=['Owner','Analyst','Viewer']
// Comparison evidence supplied by the synthetic report, never computed by the UI.
export const movements=[
  ['+200,000','+25%'],['+80,000','+50%'],[],[],
  ['+120,000','+25%'],['+110,000','+45.83%'],['0 percentage points'],
  ['+5 percentage points'],['+4 percentage points'],['0.00×'],['0.00×'],['+80,000'],
]

export const years=[
  {
    year:'2025',revision:'R2',revenue:'1,000,000',cost:'400,000',gross:'600,000',expenses:'250,000',
    operating:'350,000',tax:'110,000',profit:'240,000',margin:'24',grossMargin:'60',opMargin:'35',
    cash:'300,000',receivables:'100,000',inventory:'120,000',current:'520,000',fixed:'480,000',
    payable:'200,000',longDebt:'200,000',equity:'600,000',ratio:'2.60',quick:'2.00',
    opening:'150,000',ocf:'300,000',capex:'100,000',investing:'−100,000',financing:'−50,000',free:'200,000',
    changes:['+25%','+50%','LKR 150,000','LKR 200,000'],marginMovement:'+4 percentage points',
  },
  {
    year:'2024',revision:'R1',revenue:'800,000',cost:'320,000',gross:'480,000',expenses:'240,000',
    operating:'240,000',tax:'80,000',profit:'160,000',margin:'20',grossMargin:'60',opMargin:'30',
    cash:'150,000',receivables:'150,000',inventory:'75,000',current:'375,000',fixed:'385,000',
    payable:'150,000',longDebt:'250,000',equity:'360,000',ratio:'2.50',quick:'2.00',
    opening:'100,000',ocf:'200,000',capex:'80,000',investing:'−80,000',financing:'−70,000',free:'120,000',
    changes:[],marginMovement:undefined,
  }
]
export type Year=typeof years[number]
export function statementRows(y:Year) {
  return [
    [['Revenue',y.revenue],['Cost of goods sold',y.cost],['Gross profit',y.gross],['Operating expenses',y.expenses],
      ['Operating profit',y.operating],['Tax',y.tax],['Net profit',y.profit]],
    [['Cash',y.cash],['Receivables',y.receivables],['Inventory',y.inventory],['Current assets',y.current],
      ['Fixed assets',y.fixed],['Current liabilities',y.payable],['Long-term debt',y.longDebt],['Equity',y.equity]],
    [['Opening cash',y.opening],['Operating cash flow',y.ocf],['Investing',y.investing],['Financing',y.financing],
      ['FX effect','0'],['Closing cash',y.cash],['Capital expenditure (included in investing)',y.capex]],
  ]
}

export function report(period:string,scenario:string,role:string) {
  const data=years[periods.indexOf(period)]
  const prior=data===years[0] && scenario!=='No comparison' ? years[1] : undefined
  const manager=role==='Owner'||role==='Administrator'
  const editor=manager||role==='Analyst'
  const status:Record<string,string[]>={
    'Partial approval':['Approved','Submitted','Approved'],
    'Missing financial data':['Approved','Approved','Missing'],
    'Draft':['Draft','Missing','Missing'],
    'Awaiting review':['Submitted','Missing','Missing'],
    'Reconciliation issue':['Approved','Approved','Draft'],
  }
  const states=status[scenario]??statements.map(()=>'Approved')
  const approved=states.filter(s=>s==='Approved').length
  const attention:Record<string,string>={
    'Partial approval':'Balance sheet awaiting review. Closing position is unavailable.',
    'Missing financial data':'Cash flow statement missing. Cash flow metrics are unavailable.',
    Draft:'Income statement in draft. Complete the remaining statements before full reporting.',
    'Awaiting review':'Income statement awaiting review. No results are approved yet.',
    'Reconciliation issue':'Cash flow draft differs from expected closing cash by LKR 1.00. Check the reported amount.',
  }
  const task=attention[scenario]??(!prior?'No comparable approved period. Showing this period only.':'')
  return {data,prior,states,manager,editor,approved,task,scenario,role,period}
}
export type Report=ReturnType<typeof report>

export type Metric={
  label:string,value:string|null,unit:string,source:number,definition:string,formula:string,
  inputs:string,limit:string,comparison?:string,reason?:string
}

export function metrics({data:y,states,prior}:Report):Metric[] {
  const row=(label:string,value:string,source:number,definition:string,formula:string,
    inputs:string,limit:string,unit='LKR',comparison?:string):Metric=>{
    const ok=states[source]==='Approved'
    return {label,value:ok?value:null,source,definition,formula,inputs:ok?inputs:'No approved inputs',limit,unit,
      comparison:ok&&prior?comparison:undefined,reason:ok?undefined:statements[source]+' · '+states[source]}
  }
  const margin=(label:string,amount:string,value:string,comparison?:string)=>
    row(label+' margin',value,0,'Share of sales retained as '+label.toLowerCase(),label+' ÷ revenue × 100',
      amount+' ÷ '+y.revenue,'Undefined for zero revenue.','%',comparison)
  return [
    row('Revenue',y.revenue,0,'Sales recognized during the year','Reported revenue','IS_REVENUE · '+y.revenue,
      'Receipts can occur in another period.','LKR',y.changes[0]),
    row('Net profit',y.profit,0,'Earnings after expenses and tax','Profit before tax − income tax',
      y.operating+' before tax − '+y.tax+' tax','Profit differs from cash generated.','LKR',y.changes[1]),
    row('Closing cash',y.cash,1,'Cash and equivalents at the reporting date','Reported cash and equivalents',
      'BS_CASH · '+y.cash,'Statement balance only. No live bank connection.','LKR',y.changes[2]),
    row('Operating cash flow',y.ocf,2,'Net cash generated by operations','Reported net operating flow',
      'CF_OPERATING · '+y.ocf,'Collection timing affects cash flow.','LKR',y.changes[3]),
    row('Gross profit',y.gross,0,'Sales after direct costs','Revenue − cost of goods sold',y.revenue+' − '+y.cost,'Depends on cost classification.'),
    row('Operating profit',y.operating,0,'Earnings from operations','Gross profit + other operating income − operating expenses',
      y.gross+' + 0 − '+y.expenses,'Excludes financing and tax.'),
    margin('Gross profit',y.gross,y.grossMargin),margin('Operating profit',y.operating,y.opMargin),
    margin('Net profit',y.profit,y.margin,'+4 percentage points'),
    row('Current ratio',y.ratio,1,'Current assets per unit of current liabilities','Current assets ÷ current liabilities',
      y.current+' ÷ '+y.payable,'Ignores timing of obligations.','×'),
    row('Quick ratio',y.quick,1,'Liquid assets per unit of current liabilities','(Cash + receivables) ÷ current liabilities',
      '('+y.cash+' + '+y.receivables+') ÷ '+y.payable,'Excludes inventory.','×'),
    row('Free cash flow',y.free,2,'Operating cash remaining after capital spending','Operating cash flow − capital expenditure',
      y.ocf+' − '+y.capex,'Requires explicit capital expenditure.'),
  ]
}
