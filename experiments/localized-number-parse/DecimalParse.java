import java.text.*;
import java.util.*;
import java.math.*;
import java.util.regex.Pattern;
public class DecimalParse {
  record Reading(String value,int consumed,boolean accepted){}
  static Reading read(Locale locale,String text){
    DecimalFormat f=(DecimalFormat)NumberFormat.getNumberInstance(locale);
    f.setParseBigDecimal(true);
    ParsePosition p=new ParsePosition(0);
    Number n=f.parse(text,p);
    String grouping=Pattern.quote(String.valueOf(f.getDecimalFormatSymbols().getGroupingSeparator()));
    String decimal=Pattern.quote(String.valueOf(f.getDecimalFormatSymbols().getDecimalSeparator()));
    // This explicit profile is ONLY non-negative ASCII-digit values, group size 3, up to 2 fractional digits.
    String grammar="(?:[0-9]+|[0-9]{1,3}(?:"+grouping+"[0-9]{3})+)(?:"+decimal+"[0-9]{1,2})?";
    boolean accepted=n instanceof BigDecimal && p.getIndex()==text.length() && text.matches(grammar);
    String value=n instanceof BigDecimal b?b.toPlainString():String.valueOf(n);
    return new Reading(value,p.getIndex(),accepted);
  }
  static void require(boolean ok){if(!ok)throw new AssertionError();}
  public static void main(String[] args){
    var en=Locale.US;var de=Locale.GERMANY;var fr=Locale.FRANCE;
    require(read(en,"1,234").value().equals("1234")&&read(en,"1,234").accepted());
    require(read(de,"1,234").value().equals("1.234")&&!read(de,"1,234").accepted());
    require(read(en,"12,34").consumed()==5&&!read(en,"12,34").accepted());
    require(read(en,"12,34oops").consumed()==5&&!read(en,"12,34oops").accepted());
    require(read(fr,"1\u202f234,56").accepted());
    require(read(en,"9,007,199,254,740,993.01").value().equals("9007199254740993.01"));
    require(read(en,"9,007,199,254,740,993.01").accepted());
    require(!read(en,"NaN").accepted()&&!read(en,"∞").accepted());
    require(!read(en,"１２３").accepted());
    require(read(de,"1.234,50").value().equals("1234.50")&&read(de,"1.234,50").accepted());
    var cases=List.of("1,234","1.234","12,34","12,34oops","1\u202f234,56",
      "9,007,199,254,740,993.01","NaN","∞","１２３","1.234,50");
    System.out.println("java="+System.getProperty("java.version")+"\tcase\tparsed\tconsumedUTF16\tprofile");
    for(var l:List.of(en,de,fr))for(var t:cases){
      var r=read(l,t);System.out.printf("%s\t%s\t%s\t%d/%d\t%s%n",
      l.toLanguageTag(),t,r.value(),r.consumed(),t.length(),r.accepted());
    }
  }
}
