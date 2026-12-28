#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Builder;
namespace Ashfall.Integration.Playable.UI
{
    public sealed partial class R23VrUI
    {
        bool stockPiecesOpen, stockSurfacesOpen;
        string stockCategory;
        int stockPage;
        static string StockLabel(R242StockEntry entry, bool duplicate)
        {
            string value=entry.name.Replace('_',' ').Trim().ToUpperInvariant();
            if (duplicate)
            {
                string suffix=entry.key.Substring(entry.key.LastIndexOf('_')+1);
                if(suffix.Length<=6) value+=" "+suffix.ToUpperInvariant();
            }
            return value.Length<=25 ? value : value.Substring(0,14).TrimEnd()+"…"+value.Substring(value.Length-9).TrimStart();
        }
        void BuildStockCatalog(R26Builder builder, bool surfaces)
        {
            var entries = surfaces ? R242Stock.Catalog.surfaces : R242Stock.Catalog.pieces;
            if(entries.Length==0)FrontText(surfaces?"NO STOCK MATERIALS":"NO STOCK PIECES",640,350,24,800);
            var categories = new SortedSet<string>(StringComparer.Ordinal);
            var ids = new List<int>();
            var names = new HashSet<string>(StringComparer.OrdinalIgnoreCase); var duplicates = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            for(int i=0;i<entries.Length;i++)
            {
                categories.Add(entries[i].category);
                if(entries[i].category==stockCategory) { ids.Add(i+1); if(!names.Add(entries[i].name))duplicates.Add(entries[i].name); }
            }
            if (ids.Count == 0) stockCategory = null;
            if(stockCategory==null)
            {
                int i=0;
                foreach(string category in categories)
                {
                    string selected=category;
                    BuilderChoice(category.ToUpperInvariant(),70+i%4*290,144+i/4*83,270,70,false,delegate { stockCategory=selected; stockPage=0; Build(); },19); i++;
                }
                FrontText(surfaces ? "STOCK MATERIALS" : "STOCK PIECES",640,111,20,800);
            }
            else
            {
                ids.Sort((a,b)=>String.Compare(entries[a-1].name,entries[b-1].name,StringComparison.OrdinalIgnoreCase));
                int pages=(ids.Count+7)/8; stockPage=Mathf.Clamp(stockPage,0,pages-1);
                for(int i=0;i<8 && stockPage*8+i<ids.Count;i++)
                {
                    int id=ids[stockPage*8+i]; var entry=entries[id-1];
                    var button=FrontButton(StockLabel(entry,duplicates.Contains(entry.name)),70+i%4*290,108+i/4*226,270,210,
                        delegate { if(surfaces) builder.SetStockMaterial(id); else builder.ChooseStock(id); },
                        Hex((surfaces ? builder.BrushStockMaterial : builder.PlaceStock)==id ? R25Theme.RaisedSelected:R25Theme.Raised),Hex(R25Theme.Text),17);
                    button.Caption.transform.localPosition=new Vector3(0,-button.Size.y*.5f+.028f,-.004f);
                    var thumbnail=R242StockPreview.Make(surfaces?0:id,surfaces?id:0,5).transform; thumbnail.SetParent(button.Surface,false);
                    var size=surfaces?Vector3.one:entry.Size;
                    thumbnail.localScale=Vector3.one*(.17f/Mathf.Max(size.x,Mathf.Max(size.y,size.z)));
                    thumbnail.localRotation=Quaternion.Euler(-22,32,0);thumbnail.localPosition=new Vector3(0,.022f,-.16f);
                }
                BuilderChoice("<",365,592,100,52,false,delegate {stockPage=(stockPage+pages-1)%pages;Build();});
                FrontText(stockCategory.ToUpperInvariant()+"   "+(stockPage+1)+" / "+pages,640,617,18,338);
                BuilderChoice(">",815,592,100,52,false,delegate {stockPage=(stockPage+1)%pages;Build();});
                BuilderChoice("CATEGORIES",70,666,265,58,false,delegate {stockCategory=null;stockPage=0;Build();});
            }
            BuilderChoice(surfaces?"PAINT PALETTE":"SHAPES",955,666,255,58,false,delegate {
                if(surfaces) stockSurfacesOpen=false;else stockPiecesOpen=false;stockCategory=null;stockPage=0;Build();});
        }
    }
}
#endif
